# Task 04: Rate Limiter

Write a Python class called `RateLimiter` that limits how often a function can be called.

## Specification

| Field | Value |
|---|---|
| Class name | RateLimiter |
| Method 1 | __init__(self, max_calls: int, window: float) |
| Method 2 | __call__(self, func: Callable) -> Callable |
| Method 3 | reset(self) -> None |
| Behavior | allows max max_calls calls within window seconds, then blocks |
| Thread safety | uses threading.Lock, thread-safe |
| Error | if max_calls <= 0 or window <= 0, raise ValueError |
| Return | when blocked, return None (don't call func) |
| Max lines | 40 lines |
| Standard lib only | yes (threading, time, functools) |
| Decorator usage | @RateLimiter(5, 1.0) syntax must work |
