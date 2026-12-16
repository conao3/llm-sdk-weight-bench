# llm-sdk-weight-bench

Reproducible binary and bundle size benchmarks for OpenAI, Anthropic, Google GenAI, and multi-provider LLM SDKs across Go, TypeScript (Cloudflare Workers), and Rust.

## Layout

- `go/web/`: Identical-routing Go `net/http` servers comparing `ServeHTTP` (`http.Handler`), `mux.HandleFunc`, and `context.WithValue` with `openai-go v4.11.0` and `anthropic-sdk-go v2.23.0`.
- `go/frameworks/`: Framework and logging triggers (`chi`, `gin` with/without `c.HTML` and `c.Set`, `slog.Info`, `fmt.Printf`) plus `bare-anthropic-http`.
- `go/direct-equiv/`: `httptest.NewTLSServer` equivalence test verifying `responses.NewResponseService` and `anthropic.NewMessageService` against `NewClient`.
- `ts/`: Pinned `wrangler 4.174.0` + `esbuild 0.27.3` metafile measurements for `fetch`, `openai`, `@anthropic-ai/sdk`, `@google/genai`, and Vercel `ai`.
- `rust/`: Locked Cargo projects comparing `ureq`, `reqwest`, `async-openai` (`responses` vs `full`), `genai`, and `rig-core`.
