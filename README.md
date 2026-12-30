<p align="center"><img src="docs/assets/banner.png" alt="llm-sdk-weight-bench: Reproducible binary and bundle size benchmarks for LLM SDKs across Go, TypeScript, and Rust" width="880"></p>
<p align="center"><strong>Reproducible binary and bundle size benchmarks for LLM SDKs across Go, TypeScript, and Rust</strong></p>
<p align="center"><a href="LICENSE"><img src="https://img.shields.io/github/license/conao3/llm-sdk-weight-bench" alt="License: Apache-2.0"></a> <a href="https://github.com/conao3/llm-sdk-weight-bench/stargazers"><img src="https://img.shields.io/github/stars/conao3/llm-sdk-weight-bench?style=flat" alt="GitHub stars"></a></p>
<p align="center"><a href="#quick-start">Quick start</a> | <a href="#benchmark-results">Benchmark results</a> | <a href="#methodology-and-layout">Methodology and layout</a> | <a href="#license">License</a></p>
<h1>llm-sdk-weight-bench</h1>

An LLM SDK can outweigh the program that calls it, and that weight counts against container images and edge bundle limits. SDK docs rarely publish sizes you can compare. `llm-sdk-weight-bench` builds small, equivalent clients for OpenAI, Anthropic, Google GenAI, and multi-provider SDKs in Go, TypeScript, and Rust, then records their sizes beside bare HTTP baselines.

## Quick start

Clone the repository and run any command from its root.

**Go** builds 8 server variants and rewrites `go/frameworks/results.json`:

```sh
python3 go/run_go_extended.py
```

**TypeScript** bundles 11 Workers with `wrangler deploy --dry-run` and rewrites `ts/results.json`. It deploys nothing:

```sh
(cd ts && pnpm install --frozen-lockfile && python3 run_ts.py)
```

**Rust** builds all 6 crates and prints each stripped binary size:

```sh
for d in rust/*/; do (cd "$d" && cargo build --profile release-strip --locked && wc -c target/release-strip/bench); done
```

## Benchmark results

<p align="center"><img src="docs/assets/sdk-weights.svg" alt="Bar charts of stripped Go binaries, minified Cloudflare Workers bundles, and stripped Rust binaries for LLM SDKs and bare HTTP clients" width="840"></p>

Bare HTTP clients are the smallest in all 3 languages, and storing SDK clients with `gin.Context.Set` beside `html/template` adds 27.2 MiB to a Go server.

1 MiB is 1,048,576 bytes and 1 KiB is 1,024 bytes. Bold marks the smallest value in each column.

### TypeScript (Cloudflare Workers)

| Case | Minified (KiB) | Minified, gzip (KiB) | Default (KiB) | Default, gzip (KiB) |
| --- | ---: | ---: | ---: | ---: |
| `bare-fetch-openai` | **0.72** | **0.49** | **1.14** | **0.62** |
| `bare-fetch-both` | 1.20 | 0.67 | 1.81 | 0.84 |
| `openai-sdk` | 365.00 | 91.21 | 966.71 | 159.34 |
| `anthropic-sdk` | 472.61 | 103.34 | 1,346.22 | 222.03 |
| `google-genai-sdk` | 478.92 | 92.74 | 1,089.32 | 140.69 |
| `openai+anthropic-sdk` | 837.57 | 193.47 | 2,314.24 | 380.52 |
| `all-three-official` | 1,317.31 | 285.80 | 3,403.99 | 520.17 |
| `vercel-ai-openai` | 1,068.19 | 243.65 | 1,953.27 | 327.97 |
| `vercel-ai-anthropic` | 961.59 | 218.34 | 1,750.00 | 298.01 |
| `vercel-ai-both` | 1,256.47 | 285.87 | 2,342.25 | 391.77 |
| `vercel-ai-both+tool+zod` | 1,256.62 | 285.95 | 2,342.54 | 391.85 |

Each official SDK produces a 365 to 479 KiB minified bundle. The same OpenAI call through bare `fetch` takes 0.72 KiB. Gzip narrows the official SDKs to 91 to 103 KiB.

### Go (`CGO_ENABLED=0 GOOS=linux GOARCH=amd64`)

Stripped builds use `-ldflags="-s -w"`. These command-line programs isolate the SDK version:

| Program | Default (MiB) | Stripped (MiB) |
| --- | ---: | ---: |
| `net/http`, no SDK | **9.33** | **6.33** |
| `openai-go` `v4.8.0` | 36.82 | 25.79 |
| `openai-go` `v4.9.0` | 30.24 | 20.20 |
| `openai-go` `v4.11.0` | 27.12 | 18.39 |
| `anthropic-sdk-go` `v2.22.0` | 17.64 | 11.91 |
| `anthropic-sdk-go` `v2.23.0` | 12.73 | 8.67 |
| Both SDKs, older versions (`v4.8.0`, `v2.22.0`) | 48.55 | 33.52 |
| Both SDKs, newer versions (`v4.11.0`, `v2.23.0`) | 30.53 | 20.71 |

Upgrading `openai-go` from `v4.8.0` to `v4.11.0` cuts the stripped binary from 25.8 MiB to 18.4 MiB. Upgrading `anthropic-sdk-go` from `v2.22.0` to `v2.23.0` cuts it from 11.9 MiB to 8.7 MiB.

These servers call both `openai-go` `v4.11.0` and `anthropic-sdk-go` `v2.24.0`:

| Server | Default (MiB) | Stripped (MiB) | SDK text symbols |
| --- | ---: | ---: | ---: |
| `net/http`, `html/template`, app struct passed to `slog` | 79.01 | 54.86 | 85,805 |
| `net/http`, `html/template`, app struct passed to `fmt` | 79.01 | 54.86 | 85,805 |
| `chi`, typed clients | **40.69** | **27.68** | 38,623 |
| `gin`, typed clients | 41.95 | 28.45 | **30,036** |
| `gin`, `gin.Context.Set` | 41.96 | 28.46 | **30,036** |
| `gin`, typed clients, `html/template` | 57.16 | 38.88 | 38,627 |
| `gin`, `gin.Context.Set`, `html/template` | 95.54 | 66.10 | 85,807 |

`html/template` looks up methods by name at run time, so the Go linker must keep every exported method on any type that reaches an interface. `gin.Context.Set` stores its value as `any`, which puts both SDK clients in that group. Together they raise the stripped `gin` server from 38.9 MiB to 66.1 MiB. Passing a struct that holds both clients to `slog` or `fmt` has a similar effect. Pass clients through typed variables or closures to keep method pruning for the SDKs.

### Rust (`--release` vs `release-strip`)

The `release-strip` profile sets `strip = true`, `lto = "thin"`, and `codegen-units = 1`.

| Case | `--release` (MiB) | `release-strip` (MiB) | Dependency crates |
| --- | ---: | ---: | ---: |
| `bare-ureq` | **5.38** | **4.37** | **102** |
| `bare-reqwest` | 6.67 | 4.99 | 154 |
| `async-openai-responses` | 9.64 | 6.87 | 194 |
| `async-openai-full` | 9.82 | 6.87 | 207 |
| `genai` | 9.75 | 7.09 | 247 |
| `rig-core` | 12.30 | 9.16 | 240 |

`async-openai` with only the `responses` feature and with `full` strips to the same size, although `full` pulls in 13 more crates.

## Methodology and layout

Each case sends a minimal prompt through 1 client or several. Lockfiles pin the dependencies, and the size runs make no API calls.

| Path | Contents | Recorded sizes |
| --- | --- | --- |
| `go/before-after/` | SDK version comparisons, with and without templates and interface storage | `results.json`, `results_iface.json` |
| `go/frameworks/` | `net/http`, `chi`, and `gin` servers | `results.json` |
| `go/direct-size/` | Clients compared with directly constructed services | `sizes.txt` |
| `go/direct-equiv/` | Tests that compare the requests from both construction styles | None |
| `go/web/` | Handler variants for `net/http` | None |
| `ts/cases/` | Worker entry points, generated by `ts/run_ts.py` | `ts/results.json` |
| `rust/*/` | 1 crate per client | `rust/results.json` |

- **Go**: `go/run_go_extended.py` builds `go/frameworks/` with `-trimpath` and `-buildvcs=false`. The other Go directories hold recorded measurements.
- **TypeScript**: sizes come from the `Total Upload` line in Wrangler's output. `ts/results.json` also stores a per-package byte breakdown from esbuild.
- **Rust**: `rust/results.json` holds recorded measurements, including section sizes and symbol counts.

JSON files store Go and Rust sizes in bytes and Wrangler sizes in KiB.

## License

Licensed under the [Apache License 2.0](LICENSE).
