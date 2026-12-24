# tb_hide/__init__.py
"""Provide a function to hide designated traceback frame(s).

This module contains a decorator `tb_hide` and a few mode enums
to hide designated traceback frame(s).

Attributes
----------
shutdown : bool
    The global switch controls whether `tb_hide` functions.
    Default value: `False`.
    If be set as `True`, this module won't hide traceback frames.
    May useful for debug.
HideMode : type[Enum]
    The type of mode to designate traceback frame(s) to be hidden.

Functions
---------
tb_hide : Callable
    The decorator to hide traceback frame(s).
"""

from functools import wraps
from typing import Any, Callable, Iterable, overload
from typing import TypeVar, ParamSpec

from .hide import HIDE, HideMode

__version__ = '0.2.0'
__author__ = 'YXProtocol'

P = ParamSpec("P")
R = TypeVar("R")
F = TypeVar("F", bound=Callable[..., Any])
shutdown: bool = False

@overload
def tb_hide(func: Callable[P, R], /, *,
            exceptions: Iterable[type[Exception]] = (Exception,),
            mode: HideMode = HideMode.HERE
            ) -> Callable[P, R]:
    ...


@overload
def tb_hide(*,
            exceptions: Iterable[type[Exception]] = (Exception,),
            mode: HideMode = HideMode.HERE
            ) -> Callable[[F], F]:
    ...


def tb_hide(function: Callable[P, R] | None = None, /, *,
            exceptions: Iterable[type[Exception]] = (Exception,),
            mode: HideMode = HideMode.HERE
            ) -> Callable[P, R] | Callable[[F], F]:
    """Decorator to hide traceback frame(s).

    A decorator to hide traceback frame(s).
    There are two ways to use this decorator:

    @tb_hide
    def decorated_function(*args, **kwargs):
        ...

    @tb_hide(...)
    def decorated_function(*args, **kwargs):
        ...

    Parameters
    ----------
    function : Callable
        Function where you want to hide traceback frame(s).
    exceptions : Iterable[type[Exception]]
        Exceptions of which you want to hide traceback frame(s).
        Default value: `(Exception,)`.
    mode : HideMode
        The mode to designate the way of hiding traceback frame(s).
        Default value: `HideMode.HERE`.
    """
    exc_tuple: tuple[type[Exception], ...] = tuple(exceptions)

    def deco(func: Callable) -> Callable:
        global shutdown
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any):
            try:
                return func(*args, **kwargs)
            except exc_tuple as exc:
                exc.__traceback__ = exc.__traceback__.tb_next  # type: ignore
                if not shutdown:
                    HIDE[mode](exc, func)
                raise
            except Exception as exc:
                exc.__traceback__ = exc.__traceback__.tb_next  # type: ignore
                raise
        return wrapper

    if function is not None:
        return deco(function)
    return deco


__all__ = ["HideMode", "tb_hide", "deco_func"]
