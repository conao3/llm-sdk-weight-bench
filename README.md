![llm-sdk-weight-bench: LLM SDK binary and bundle size benchmarks](docs/assets/banner.png)

# llm-sdk-weight-bench

Reproducible binary and bundle size benchmarks for OpenAI, Anthropic, Google GenAI, and multi-provider LLM SDKs across Go, TypeScript (Cloudflare Workers), and Rust.

## Reproduction Commands

### Go (`go1.27.4`, `CGO_ENABLED=0 GOOS=linux GOARCH=amd64`)

1. Web server 4 patterns (`go/web/`):
   ```sh
   cd go/web
   for f in handler_notpl handlefunc ctx_withvalue handler; do
     CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build -mod=readonly -trimpath -buildvcs=false -o "bin_$f" "$f.go"
     CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build -mod=readonly -trimpath -buildvcs=false -ldflags="-s -w" -o "bin_${f}_s" "$f.go"
   done
   ```
2. Frameworks and logging (`go/frameworks/`, builds all 8 `.go` files using locked `go.mod`/`go.sum`):
   ```sh
   python3 go/run_go_extended.py
   ```
3. Direct sub-service HTTPS equivalence test (`go/direct-equiv/`):
   ```sh
   cd go/direct-equiv && CGO_ENABLED=0 go test -v -count=1 .
   ```
4. Before/after SDK versions (`go/before-after/`):
   ```sh
   for d in go/before-after/*/; do
     (cd "$d" && CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build -mod=readonly -trimpath -buildvcs=false -o bin_default . && wc -c bin_default)
   done
   ```
5. Direct sub-service vs `NewClient` size comparison (`go/direct-size/`):
   ```sh
   cd go/direct-size
   for f in client_unrelated direct_unrelated; do
     CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build -mod=readonly -trimpath -buildvcs=false -o "bin_$f" "$f.go" && wc -c "bin_$f"
   done
   ```

### TypeScript / Cloudflare Workers (`wrangler 4.174.0`, `esbuild 0.27.3`)

Note: `ts/run_ts.py` regenerates `ts/cases/` from embedded templates before running `wrangler` and `esbuild`.
```sh
cd ts && pnpm install --frozen-lockfile && python3 run_ts.py
```

### Rust (`rustc 1.99.1`)

Each directory under `rust/` contains locked `Cargo.toml`, `Cargo.lock`, and `src/main.rs`:
```sh
cd rust/async-openai-full
cargo build --release --locked
cargo build --profile release-strip --locked
```
