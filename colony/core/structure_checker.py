import ast


class StructureChecker:
    MAX_INHERITANCE = 2
    MAX_COMPLEXITY_CORE = 4
    MAX_COMPLEXITY_API = 7

    def check_inheritance_depth(self, code: str) -> list[dict]:
        try:
            tree = ast.parse(code)
        except SyntaxError:
            return [{"check": "inheritance_depth", "status": "ERROR", "detail": "Cannot parse code"}]

        results = []
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                bases = [b for b in node.bases if isinstance(b, ast.Name)]
                for base in bases:
                    depth = self._inheritance_depth(tree, base.id, 0)
                    if depth > self.MAX_INHERITANCE:
                        results.append({
                            "check": "inheritance_depth",
                            "class": node.name,
                            "depth": depth,
                            "max": self.MAX_INHERITANCE,
                            "status": "FAIL" if depth > self.MAX_INHERITANCE + 1 else "WARN",
                        })
        return results

    def check_cyclomatic_complexity(self, code: str, mode="core") -> list[dict]:
        try:
            tree = ast.parse(code)
        except SyntaxError:
            return [{"check": "complexity", "status": "ERROR", "detail": "Cannot parse code"}]

        max_cc = self.MAX_COMPLEXITY_CORE if mode == "core" else self.MAX_COMPLEXITY_API
        results = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                cc = self._complexity(node)
                if cc > max_cc:
                    results.append({
                        "check": "complexity",
                        "function": node.name,
                        "complexity": cc,
                        "max": max_cc,
                        "status": "FAIL" if cc > max_cc * 1.5 else "WARN",
                    })
        return results

    def check_composition(self, code: str) -> list[dict]:
        try:
            tree = ast.parse(code)
        except SyntaxError:
            return []

        classes = [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
        results = []
        for cls in classes:
            has_inheritance = bool([b for b in cls.bases if isinstance(b, ast.Name)])
            method_count = len([n for n in ast.walk(cls) if isinstance(n, ast.FunctionDef)])
            if has_inheritance and method_count > 10:
                results.append({
                    "check": "composition",
                    "class": cls.name,
                    "methods": method_count,
                    "detail": "Large inherited class — consider composition",
                    "status": "WARN",
                })
        return results

    def _inheritance_depth(self, tree, class_name: str, depth: int) -> int:
        if depth > 10:
            return depth
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef) and node.name == class_name:
                bases = [b for b in node.bases if isinstance(b, ast.Name)]
                if not bases:
                    return depth
                return max(self._inheritance_depth(tree, b.id, depth + 1) for b in bases)
        return depth

    def _complexity(self, node: ast.AST) -> int:
        cc = 1
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.AsyncFor,
                                 ast.ExceptHandler, ast.With, ast.AsyncWith,
                                 ast.Assert, ast.BoolOp)):
                cc += 1
            elif isinstance(child, ast.Try):
                cc += len(child.handlers)
        return cc
