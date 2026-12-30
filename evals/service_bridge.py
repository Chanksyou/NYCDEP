"""Black-box dynamic service discovery bridge for optional live rules_engine & knowledge_ai runs."""

from __future__ import annotations

import asyncio
import importlib
import inspect
import pkgutil
from collections.abc import Callable
from dataclasses import dataclass, field
from types import ModuleType
from typing import Any, get_type_hints

from dep_contracts.ai import AskDEPRequest, CitedAnswer

from evals.loader import RULE_INPUT_MODELS
from evals.schema import RuleTarget

_RULE_NAME_HINTS: dict[RuleTarget, tuple[str, ...]] = {
    RuleTarget.HWAP: ("evaluate_hwap", "check_hwap", "hwap"),
    RuleTarget.LEAK_FORGIVENESS: (
        "evaluate_leak_forgiveness",
        "check_leak_forgiveness",
        "leak_forgiveness",
    ),
    RuleTarget.ASBESTOS: ("evaluate_asbestos", "check_asbestos", "asbestos"),
    RuleTarget.USWR: ("evaluate_uswr", "check_uswr", "uswr"),
    RuleTarget.TRIAGE_311: ("triage_311", "evaluate_triage_311", "route_311"),
}

_AI_METHOD_HINTS: tuple[str, ...] = ("ask_dep", "answer_question", "ask", "answer", "query")


@dataclass
class MountedServices:
    """Discovered black-box entrypoints for deterministic rules and grounded AI."""

    rules_callables: dict[RuleTarget, Callable[[Any], Any]] = field(default_factory=dict)
    ask_callable: Callable[[AskDEPRequest], CitedAnswer] | None = None

    @property
    def has_rules(self) -> bool:
        return bool(self.rules_callables)

    @property
    def has_ai(self) -> bool:
        return self.ask_callable is not None


def _iter_package_modules(pkg_name: str) -> list[ModuleType]:
    try:
        root_mod = importlib.import_module(pkg_name)
    except ImportError:
        return []
    modules = [root_mod]
    pkg_path = getattr(root_mod, "__path__", None)
    if pkg_path is None:
        return modules
    for mod_info in pkgutil.iter_modules(pkg_path):
        if mod_info.name.startswith("test") or mod_info.name == "tests":
            continue
        try:
            modules.append(importlib.import_module(f"{pkg_name}.{mod_info.name}"))
        except Exception:
            continue
    return modules


def _first_param_annotation(fn: Callable[..., Any]) -> Any:
    try:
        sig = inspect.signature(fn)
    except (TypeError, ValueError):
        return None
    params = [
        p
        for p in sig.parameters.values()
        if p.name != "self"
        and p.kind in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
    ]
    if not params:
        return None
    try:
        hints = get_type_hints(fn)
    except Exception:
        hints = {}
    return hints.get(params[0].name, params[0].annotation)


def _wrap_sync(fn: Callable[[Any], Any]) -> Callable[[Any], Any]:
    if inspect.iscoroutinefunction(fn):

        def _runner(arg: Any) -> Any:
            return asyncio.run(fn(arg))

        return _runner
    return fn


def _discover_rules() -> dict[RuleTarget, Callable[[Any], Any]]:
    found: dict[RuleTarget, Callable[[Any], Any]] = {}
    modules = _iter_package_modules("services.rules_engine")
    if not modules:
        return found

    for target, model_cls in RULE_INPUT_MODELS.items():
        for mod in modules:
            for name, obj in inspect.getmembers(mod, inspect.isfunction):
                if name.startswith("_"):
                    continue
                ann = _first_param_annotation(obj)
                if ann is model_cls or (
                    isinstance(ann, str) and ann.endswith(model_cls.__name__)
                ):
                    found[target] = _wrap_sync(obj)
                    break
            if target in found:
                break
        if target not in found:
            for mod in modules:
                for hint in _RULE_NAME_HINTS[target]:
                    fn = getattr(mod, hint, None)
                    if callable(fn):
                        found[target] = _wrap_sync(fn)
                        break
                if target in found:
                    break
    return found


def _discover_ai() -> Callable[[AskDEPRequest], CitedAnswer] | None:
    modules = _iter_package_modules("services.knowledge_ai")
    if not modules:
        return None

    for mod in modules:
        for name, obj in inspect.getmembers(mod, inspect.isfunction):
            if name.startswith("_"):
                continue
            ann = _first_param_annotation(obj)
            if ann is AskDEPRequest or (isinstance(ann, str) and "AskDEPRequest" in ann):
                return _wrap_sync(obj)

    for mod in modules:
        for _, cls in inspect.getmembers(mod, inspect.isclass):
            if cls.__module__ != mod.__name__:
                continue
            for method_name in _AI_METHOD_HINTS:
                method = getattr(cls, method_name, None)
                if method is None or not callable(method):
                    continue
                ann = _first_param_annotation(method)
                if ann is AskDEPRequest or (isinstance(ann, str) and "AskDEPRequest" in ann):
                    try:
                        instance = cls()
                    except Exception:
                        continue
                    return _wrap_sync(getattr(instance, method_name))
    return None


def discover_services() -> MountedServices:
    """Discover any live services.rules_engine / services.knowledge_ai modules available."""
    return MountedServices(
        rules_callables=_discover_rules(),
        ask_callable=_discover_ai(),
    )
