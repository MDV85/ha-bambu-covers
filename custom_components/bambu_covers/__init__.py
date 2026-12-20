"""Bambu Covers: сохраняет обложки моделей Bambu Lab и хранит последние N штук."""
from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import os
import re
import shutil
import time

from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import async_track_state_change_event

from .const import (
    CONF_IMAGE,
    CONF_KEEP,
    CONF_TASK,
    CONF_WEIGHT,
    DEFAULT_KEEP,
    DIR_NAME,
    DOMAIN,
    SIGNAL_UPDATE,
    URL_BASE,
)

_LOGGER = logging.getLogger(__name__)
PLATFORMS = [Platform.SENSOR]
BAD = {"unknown", "unavailable", "none", ""}
DELAY = 5


def _dir(hass: HomeAssistant) -> str:
    return hass.config.path(DIR_NAME)


def _read_index(path: str) -> dict:
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except Exception:  # noqa: BLE001
        return {}


def _clear_files(folder: str) -> None:
    """Удалить все картинки и очистить индекс."""
    try:
        names = os.listdir(folder)
    except OSError:
        return
    for fn in names:
        if fn.endswith(".png"):
            try:
                os.remove(os.path.join(folder, fn))
            except OSError:
                pass
    ip = os.path.join(folder, "index.json")
    tmp = ip + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump({}, fh)
    os.replace(tmp, ip)


def weight_entity(data: dict) -> str:
    """Датчик веса: из настроек или рядом с датчиком названия задания."""
    w = data.get(CONF_WEIGHT)
    if w:
        return w
    t = str(data.get(CONF_TASK, ""))
    return t[: -len("_task_name")] + "_print_weight" if t.endswith("_task_name") else ""


_EXT_RE = re.compile(r"\.(?:gcode\.)?3mf$|\.gcode$", re.IGNORECASE)


def _norm(name: str) -> str:
    """Канонизировать название задания.

    Принтер отдаёт имя непостоянно (то «Lamp», то «Lamp.3mf», то с хвостовым
    «_»), из-за чего одна модель попадала в индекс под несколькими ключами и
    часть обложек не находилась. Приводим к единому виду: убираем расширение
    (.3mf/.gcode.3mf/.gcode), «_» → пробел, схлопываем пробелы.
    """
    s = _EXT_RE.sub("", str(name))
    s = re.sub(r"_+", " ", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def _norm_key(key: str) -> str:
    """Канонизировать ключ индекса, сохранив суффикс «|вес»."""
    name, sep, w = str(key).rpartition("|")
    if sep and w.isdigit():
        nm = _norm(name)
        return f"{nm}|{w}" if nm else ""
    return _norm(key)


def make_keys(name: str, weight) -> list[str]:
    """Ключ «название|вес» (если вес известен) и запасной ключ по названию."""
    nm = _norm(name)
    if not nm:
        return []
    keys = []
    try:
        w = round(float(weight))
    except (TypeError, ValueError):
        w = 0
    if w > 0:
        keys.append(f"{nm}|{w}")
    keys.append(nm)
    return keys


def _migrate_index(folder: str) -> dict:
    """Разово привести старый индекс к нормализованным ключам.

    Схлопывает дубли одной модели (при коллизии ключа оставляем свежую запись)
    и удаляет осиротевшие файлы картинок. Идемпотентно: на уже нормализованном
    индексе ничего не пишет.
    """
    ip = os.path.join(folder, "index.json")
    idx = _read_index(ip)
    if not idx:
        return idx
    newidx: dict = {}
    changed = False
    for k, v in idx.items():
        nk = _norm_key(k)
        if not nk:
            changed = True
            continue
        if nk != k:
            changed = True
        cur = newidx.get(nk)
        if cur is None or v.get("t", 0) >= cur.get("t", 0):
            newidx[nk] = v
    if not changed:
        return idx
    keepf = {v.get("f") for v in newidx.values() if v.get("f")}
    try:
        for fn in os.listdir(folder):
            if fn.endswith(".png") and fn not in keepf:
                try:
                    os.remove(os.path.join(folder, fn))
                except OSError:
                    pass
    except OSError:
        pass
    tmp = ip + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(newidx, fh, ensure_ascii=False)
    os.replace(tmp, ip)
    return newidx


def _save(folder: str, keys: list[str], data: bytes, keep: int) -> dict:
    os.makedirs(folder, exist_ok=True)
    fn = hashlib.sha1(keys[0].encode("utf-8")).hexdigest()[:16] + ".png"
    with open(os.path.join(folder, fn), "wb") as fh:
        fh.write(data)
    idx = _read_index(os.path.join(folder, "index.json"))
    old = dict(idx)
    now = time.time()
    for k in keys:
        idx[k] = {"f": fn, "t": now}
    return _prune_write(folder, idx, keep, old)


def files_of(idx: dict) -> list[str]:
    """Файлы картинок от новых к старым, без повторов."""
    out = []
    for _, v in sorted(idx.items(), key=lambda kv: kv[1].get("t", 0), reverse=True):
        f = v.get("f")
        if f and f not in out:
            out.append(f)
    return out


def _prune_write(folder: str, idx: dict, keep: int, old: dict | None = None) -> dict:
    keepf = set(files_of(idx)[:keep])
    kept = {k: v for k, v in idx.items() if v.get("f") in keepf}
    before = {v.get("f") for v in list((old or {}).values()) + list(idx.values())}
    for f in before - keepf:
        if f:
            try:
                os.remove(os.path.join(folder, f))
            except OSError:
                pass
    ip = os.path.join(folder, "index.json")
    tmp = ip + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(kept, fh, ensure_ascii=False)
    os.replace(tmp, ip)
    return kept


async def _get_image(hass: HomeAssistant, entity_id: str) -> bytes | None:
    comp = hass.data.get("image")
    ent = comp.get_entity(entity_id) if comp is not None else None
    if ent is None:
        return None
    try:
        return await ent.async_image()
    except Exception as err:  # noqa: BLE001
        _LOGGER.warning("Не удалось получить обложку %s: %s", entity_id, err)
        return None


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Запуск записи интеграции."""
    folder = _dir(hass)
    await hass.async_add_executor_job(os.makedirs, folder, 0o755, True)

    store = hass.data.setdefault(DOMAIN, {})
    if not store.get("_static"):
        await hass.http.async_register_static_paths(
            [StaticPathConfig(URL_BASE, folder, False)]
        )
        store["_static"] = True

    if not store.get("_service"):
        async def _clear(call) -> None:
            await hass.async_add_executor_job(_clear_files, _dir(hass))
            for eid, st in store.items():
                if isinstance(st, dict) and "index" in st:
                    st["index"] = {}
                    st["last"] = None
                    async_dispatcher_send(hass, SIGNAL_UPDATE.format(eid))

        hass.services.async_register(DOMAIN, "clear", _clear)
        store["_service"] = True

    image_id = entry.data[CONF_IMAGE]
    task_id = entry.data[CONF_TASK]
    weight_id = weight_entity(entry.data)

    def keep() -> int:
        return int(entry.options.get(CONF_KEEP, entry.data.get(CONF_KEEP, DEFAULT_KEEP)))

    if not store.get("_migrated"):
        await hass.async_add_executor_job(_migrate_index, folder)
        store["_migrated"] = True

    state = {"index": await hass.async_add_executor_job(_read_index, os.path.join(folder, "index.json")), "last": None}
    store[entry.entry_id] = state

    async def capture(_now=None) -> None:
        await asyncio.sleep(DELAY)
        task = hass.states.get(task_id)
        img = hass.states.get(image_id)
        if task is None or img is None or str(task.state).lower() in BAD or str(img.state).lower() in BAD:
            return
        wst = hass.states.get(weight_id) if weight_id else None
        keys = make_keys(str(task.state).strip(), wst.state if wst is not None else None)
        if not keys:
            return
        sig = f"{keys[0]}|{img.state}"
        if sig == state["last"]:
            return
        data = await _get_image(hass, image_id)
        if not data or len(data) < 100:
            return
        state["last"] = sig
        state["index"] = await hass.async_add_executor_job(_save, folder, keys, data, keep())
        async_dispatcher_send(hass, SIGNAL_UPDATE.format(entry.entry_id))

    @callback
    def on_change(event: Event) -> None:
        entry.async_create_background_task(hass, capture(), "bambu_covers_capture")

    entry.async_on_unload(async_track_state_change_event(hass, [e for e in (image_id, weight_id) if e], on_change))
    entry.async_on_unload(entry.add_update_listener(_options_updated))

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_create_background_task(hass, capture(), "bambu_covers_capture")
    return True


async def _options_updated(hass: HomeAssistant, entry: ConfigEntry) -> None:
    st = hass.data[DOMAIN].get(entry.entry_id)
    if st is not None:
        k = int(entry.options.get(CONF_KEEP, DEFAULT_KEEP))
        st["index"] = await hass.async_add_executor_job(_prune_write, _dir(hass), dict(st["index"]), k)
        async_dispatcher_send(hass, SIGNAL_UPDATE.format(entry.entry_id))


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if ok:
        store = hass.data[DOMAIN]
        store.pop(entry.entry_id, None)
        if not any(isinstance(v, dict) and "index" in v for v in store.values()):
            if store.pop("_service", False):
                hass.services.async_remove(DOMAIN, "clear")
    return ok


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """При удалении интеграции стираем все сохранённые обложки."""
    await hass.async_add_executor_job(shutil.rmtree, _dir(hass), True)
