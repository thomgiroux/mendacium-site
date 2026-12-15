"""Numeric expression synthesis and execution only. No host-language code evaluation."""

import ctypes
import json
import math
import os
import resource
import sys


def seal():
    lib = ctypes.CDLL("libseccomp.so.2")
    lib.seccomp_init.restype = ctypes.c_void_p
    ctx = ctypes.c_void_p(lib.seccomp_init(0x00050001))  # EPERM by default
    if not ctx:
        raise RuntimeError("filter unavailable")
    for name in "read write close brk mmap munmap mremap madvise clock_gettime futex rt_sigreturn exit exit_group".split():
        nr = lib.seccomp_syscall_resolve_name(name.encode())
        if nr < 0 or lib.seccomp_rule_add(ctx, 0x7FFF0000, nr, 0):
            raise RuntimeError(name)
    for key, n in [
        (resource.RLIMIT_CPU, 8),
        (resource.RLIMIT_AS, 192 << 20),
        (resource.RLIMIT_NOFILE, 3),
        (resource.RLIMIT_CORE, 0),
        (resource.RLIMIT_FSIZE, 0),
    ]:
        resource.setrlimit(key, (n, n))
    if lib.seccomp_load(ctx):
        raise RuntimeError("cannot isolate")


def compile_program(expr, width, depth=0):
    if depth > 12:
        raise ValueError("depth")
    if type(expr) is int and 0 <= expr < width:
        return [expr]
    if (
        type(expr) is not list
        or len(expr) != 3
        or expr[0] not in ("+", "-", "min", "max", "*")
    ):
        raise ValueError("instruction")
    code = (
        compile_program(expr[1], width, depth + 1)
        + compile_program(expr[2], width, depth + 1)
        + [expr[0]]
    )
    if len(code) > 63:
        raise ValueError("budget")
    return code


def execute(code, x):
    stack = []
    for op in code:
        if type(op) is int:
            stack.append(x[op])
            continue
        b, a = stack.pop(), stack.pop()
        n = (
            a + b
            if op == "+"
            else a - b
            if op == "-"
            else min(a, b)
            if op == "min"
            else max(a, b)
            if op == "max"
            else a * b
        )
        stack.append(max(-100, min(100, n)))
    return round(stack[0], 7)


def canonical(code):
    if type(code) is int:
        return str(code)
    op, a, b = code
    children = [canonical(a), canonical(b)]
    if op != "-":
        children.sort()
    return op + "(" + ",".join(children) + ")"


def propose(data):
    # Induce a discriminating subtree on the currently misranked feature pairs.
    n = data["width"]
    errors = data["errors"]
    if not errors:
        return []

    def gain(expr):
        code = compile_program(expr, n)
        margins = [execute(code, a) - execute(code, b) for a, b in errors]
        return round(sum(math.tanh(6 * m) for m in margins) / len(margins), 6)

    pool = list(range(n))
    best = sorted(pool, key=gain, reverse=True)[:5]
    for a in best:
        for b in range(n):
            if a != b:
                pool.extend([[op, a, b] for op in ("+", "-", "*", "min", "max")])

    def rank(expr):
        code = compile_program(expr, n)
        control = data["controls"]
        loss = sum(execute(code, a) < execute(code, b) for a, b in control) / len(
            control
        )
        return gain(expr) - 2 * loss

    ranked = sorted(((rank(e), e) for e in pool), key=lambda z: -z[0])
    proposals = []
    key = str if data.get("historical") else canonical
    known = {key(x) for x in data["seen"]}
    parent = data["parent"]
    for score, expr in ranked:
        if score <= 0:
            break
        for program in (
            [expr]
            if parent is None
            else [["+", parent, expr], ["+", parent, ["*", expr, expr]], expr]
        ):
            if key(program) not in known:
                known.add(key(program))
                proposals.append([program, gain(expr), expr])
                if len(proposals) == 6:
                    return proposals
    return proposals


def main():
    seal()
    data = json.loads(sys.stdin.buffer.read(8 << 20))
    if data.get("probe"):
        try:
            os.open("/", os.O_RDONLY)
        except PermissionError:
            print("true")
            return
        raise RuntimeError("filesystem reachable")
    if "errors" in data:
        result = propose(data)
    else:
        code = compile_program(data["program"], data["width"])
        result = [execute(code, x) for x in data["rows"]]
    print(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()
