<p align="center"><img src="docs/assets/banner.png" alt="llm-sdk-weight-bench: Reproducible binary and bundle size benchmarks for LLM SDKs across Go, TypeScript, and Rust" width="880"></p>
<p align="center"><strong>Reproducible binary and bundle size benchmarks for LLM SDKs across Go, TypeScript, and Rust</strong></p>
<p align="center"><a href="LICENSE"><img src="https://img.shields.io/github/license/conao3/llm-sdk-weight-bench" alt="License: Apache-2.0"></a> <a href="https://github.com/conao3/llm-sdk-weight-bench/stargazers"><img src="https://img.shields.io/github/stars/conao3/llm-sdk-weight-bench?style=flat" alt="GitHub stars"></a></p>
<p align="center"><a href="#quick-start">Quick start</a> | <a href="#benchmarks">Benchmarks</a> | <a href="#output">Output</a> | <a href="#license">License</a></p>
<h1>llm-sdk-weight-bench</h1>

Choosing an LLM SDK for compiled binaries or edge runtimes has a direct impact on artifact weight, cold-start times, and bundle budgets, yet provider docs rarely compare sizes under identical build settings. `llm-sdk-weight-bench` provides reproducible binary and bundle size benchmarks for OpenAI, Anthropic, Google GenAI, and multi-provider SDKs across Go, TypeScript Cloudflare Workers, and Rust.

## Quick Start

Run the Go extended benchmark suite:

```sh
python3 go/run_go_extended.py
```

Run the TypeScript Cloudflare Workers bundle benchmark:

```sh
cd ts
pnpm install --frozen-lockfile
python3 run_ts.py
```

Build the Rust release and stripped-release targets:

```sh
cargo build --release --locked
cargo build --profile release-strip --locked
```

## Benchmarks

Each target measures minimal client programs built with locked dependencies across OpenAI, Anthropic, Google GenAI, and multi-provider SDKs:

- `go/`: Go compiled binary size measurements driven by `go/run_go_extended.py`.
- `ts/`: Cloudflare Workers bundle size measurements using `pnpm install --frozen-lockfile` and `ts/run_ts.py`.
- `rust/`: Rust compiled binary sizes comparing `--release --locked` and `--profile release-strip --locked`.

## Output

Each language directory writes its collected size measurements as JSON files alongside the benchmark scripts so results can be diffed or charted across SDK releases.

## License

Licensed under the [Apache-2.0](LICENSE) License.
