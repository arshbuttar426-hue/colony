# Task 02: Debounce Function

Write a JavaScript function called `debounce` that debounces a function call.

## Specification

| Field | Value |
|---|---|
| Function name | debounce |
| Export | default export |
| Parameter 1 | fn: Function |
| Parameter 2 | delay: number = 300 |
| Parameter 3 | immediate: boolean = false |
| Returns | Function (the debounced version) |
| Behavior (immediate=false) | fn called after delay ms of no calls |
| Behavior (immediate=true) | fn called immediately on first call, then debounced |
| Must preserve | `this` context |
| Must preserve | all arguments passed to debounced function |
| Must have | cancel() method on returned function |
| Must have | flush() method on returned function |
| Error handling | if fn is not a function, throw TypeError |
| Max lines | 25 lines |
| Edge case | immediate=true with rapid calls: only first fires, trailing fires after delay |
