#!/usr/bin/env bash
# 一键验证模板：复制到项目 scripts/verify.sh，按项目实际检查改。
# 原则：lint + 类型 + 相关测试，目标一分钟内；没有检查可跑时报错，不假绿。
set -u
fail=0
ran=0
run() {
  ran=1
  echo "RUN $*"
  if "$@"; then
    echo "PASS $*"
  else
    echo "FAIL $*" >&2
    fail=1
  fi
}

# Python
if [ -f pyproject.toml ] || [ -f requirements.txt ] || [ -f ruff.toml ] || [ -f .ruff.toml ]; then
  py=""
  [ -f uv.lock ] && py="uv run"
  if [ -f ruff.toml ] || [ -f .ruff.toml ] || grep -qs 'ruff' pyproject.toml; then
    if [ -n "$py" ] || command -v ruff >/dev/null; then
      run $py ruff check .
    else
      echo "SKIP ruff (not installed)" >&2
    fi
  fi
  if [ -d tests ] || [ -d test ]; then run $py pytest -q -x; fi
fi

# Node
# Optional project policy, e.g. VERIFY_NODE_REQUIRED="typecheck test".
if [ -n "${VERIFY_NODE_REQUIRED:-}" ] && [ ! -f package.json ]; then
  echo "FAIL required Node checks need package.json" >&2
  fail=1
fi
if [ -f package.json ]; then
  pm=npm
  if [ -f pnpm-lock.yaml ]; then pm=pnpm
  elif [ -f yarn.lock ]; then pm=yarn
  elif [ -f bun.lock ] || [ -f bun.lockb ]; then pm=bun
  fi

  # Read names only. The package manager runs the configured commands.
  runtime=node
  if ! command -v node >/dev/null && command -v bun >/dev/null; then runtime=bun; fi
  if checks=$("$runtime" -e '
    const pkg = JSON.parse(require("fs").readFileSync("package.json", "utf8"));
    const isMap = value => value && typeof value === "object" && !Array.isArray(value);
    if (!isMap(pkg)) throw Error("Invalid package.json");
    let manager = process.argv[1];
    if ("packageManager" in pkg) {
      const value = pkg.packageManager;
      const match = typeof value === "string" && /^(npm|pnpm|yarn|bun)(?:@[^\s]+)?$/.exec(value);
      if (!match) throw Error("Unsupported packageManager");
      manager = match[1];
    }
    const { scripts = {} } = pkg;
    if (!isMap(scripts)) throw Error("Invalid scripts field");
    const names = ["lint", "typecheck", "type-check", "test"];
    const selected = names.filter(name => name in scripts);
    const categories = ["lint", "typecheck", "test"];
    const required = (process.env.VERIFY_NODE_REQUIRED || "").split(/\s+/).filter(Boolean);
    for (const name of required) {
      if (!categories.includes(name)) throw Error("Unknown required check: " + name);
    }
    for (const name of categories) {
      if (selected.includes(name) || (name === "typecheck" && selected.includes("type-check"))) continue;
      if (required.includes(name)) throw Error("Missing required check: " + name);
      console.error("SKIP " + name + " (not configured)");
    }
    for (const name of selected) {
      if (typeof scripts[name] !== "string" || !scripts[name].trim())
        throw Error("Invalid script: " + name);
    }
    process.stdout.write([manager, ...selected].join(" "));
  ' "$pm"); then
    read -r -a tasks <<< "$checks"
    for check in "${tasks[@]:1}"; do run "${tasks[0]}" run "$check"; done
  else
    echo "FAIL reading package.json scripts" >&2
    fail=1
  fi
fi

# Go / Rust
[ -f go.mod ] && { run go vet ./...; run go test ./...; }
[ -f Cargo.toml ] && run cargo test -q

# Opt in to project-specific wrappers and mobile SDKs.
case "${VERIFY_PROFILE:-}" in
  "") ;;
  java)
    if [ -f gradlew ]; then run bash ./gradlew test
    elif [ -f mvnw ]; then run bash ./mvnw test
    else echo "FAIL java requires gradlew or mvnw" >&2; fail=1; fi ;;
  android) run bash ./gradlew lintDebug testDebugUnitTest ;;
  flutter) run flutter analyze; run flutter test ;;
  *) echo "FAIL unknown VERIFY_PROFILE" >&2; fail=1 ;;
esac

if [ "$ran" = 0 ]; then
  echo "verify.sh: 未检测到任何检查，请按项目实际情况编辑 scripts/verify.sh" >&2
  exit 1
fi
exit $fail
