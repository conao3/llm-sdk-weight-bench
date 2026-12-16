import os, subprocess, pathlib, shutil, json

BASE = pathlib.Path(".").resolve()
env = os.environ.copy()
env["CGO_ENABLED"] = "0"
env["GOOS"] = "linux"
env["GOARCH"] = "amd64"
env["GOWORK"] = "off"

COMMON_HANDLERS = '''
func (a *App) handleChat(w http.ResponseWriter, r *http.Request) {
\tresp, err := a.openai.Responses.New(r.Context(), responses.ResponseNewParams{
\t\tInput: responses.ResponseNewParamsInputUnion{OfString: param.NewOpt("hello")},
\t\tModel: "gpt-4.1",
\t})
\tif err == nil {
\t\tfmt.Fprintln(w, resp.OutputText())
\t}
\tmsg, err := a.anthropic.Messages.New(r.Context(), anthropic.MessageNewParams{
\t\tMaxTokens: 1024,
\t\tModel:     anthropic.Model("claude-sonnet-4-5-20250929"),
\t\tMessages:  []anthropic.MessageParam{anthropic.NewUserMessage(anthropic.NewTextBlock("hello"))},
\t})
\tif err == nil {
\t\tfmt.Fprintln(w, msg.ID)
\t}
}
'''

# Test 1: slog.Info("started", "app", app) on mux.HandleFunc + html/template
SLOG_APP = '''package main

import (
\t"fmt"
\t"html/template"
\t"log/slog"
\t"net/http"
\t"github.com/anthropics/anthropic-sdk-go/v2"
\t"github.com/openai/openai-go/v4"
\t"github.com/openai/openai-go/v4/packages/param"
\t"github.com/openai/openai-go/v4/responses"
)

type App struct {
\topenai    *openai.Client
\tanthropic *anthropic.Client
\ttmpl      *template.Template
}

func (a *App) handlePage(w http.ResponseWriter, r *http.Request) {
\t_ = a.tmpl.Execute(w, "hello")
}
''' + COMMON_HANDLERS + '''
func main() {
\toc := openai.NewClient()
\tac := anthropic.NewClient()
\tapp := &App{
\t\topenai:    &oc,
\t\tanthropic: &ac,
\t\ttmpl:      template.Must(template.New("p").Parse("<p>{{.}}</p>")),
\t}
\tslog.Info("server ready", "app", app)
\tmux := http.NewServeMux()
\tmux.HandleFunc("/page", app.handlePage)
\tmux.HandleFunc("/chat", app.handleChat)
\t_ = http.ListenAndServe(":8080", mux)
}
'''

# Test 2: fmt.Printf("%T", app) on mux.HandleFunc + html/template
FMT_APP = SLOG_APP.replace('\t"log/slog"\n', '').replace('slog.Info("server ready", "app", app)', 'fmt.Printf("%T\\n", app)')

# Test 3: gin WITHOUT importing html/template in user code (gin internally imports html/template!)
GIN_SET = '''package main

import (
\t"fmt"
\t"net/http"
\t"github.com/anthropics/anthropic-sdk-go/v2"
\t"github.com/gin-gonic/gin"
\t"github.com/openai/openai-go/v4"
\t"github.com/openai/openai-go/v4/packages/param"
\t"github.com/openai/openai-go/v4/responses"
)

func main() {
\toc := openai.NewClient()
\tac := anthropic.NewClient()
\tr := gin.New()
\tr.Use(func(c *gin.Context) {
\t\tc.Set("openai", &oc)
\t\tc.Set("anthropic", &ac)
\t\tc.Next()
\t})
\tr.GET("/chat", func(c *gin.Context) {
\t\to := c.MustGet("openai").(*openai.Client)
\t\tresp, err := o.Responses.New(c.Request.Context(), responses.ResponseNewParams{
\t\t\tInput: responses.ResponseNewParamsInputUnion{OfString: param.NewOpt("hello")},
\t\t\tModel: "gpt-4.1",
\t\t})
\t\tif err == nil {
\t\t\tfmt.Fprintln(c.Writer, resp.OutputText())
\t\t}
\t\ta := c.MustGet("anthropic").(*anthropic.Client)
\t\tmsg, err := a.Messages.New(c.Request.Context(), anthropic.MessageNewParams{
\t\t\tMaxTokens: 1024,
\t\t\tModel:     anthropic.Model("claude-sonnet-4-5-20250929"),
\t\t\tMessages:  []anthropic.MessageParam{anthropic.NewUserMessage(anthropic.NewTextBlock("hello"))},
\t\t})
\t\tif err == nil {
\t\t\tfmt.Fprintln(c.Writer, msg.ID)
\t\t}
\t})
\t_ = http.ListenAndServe(":8080", r)
}
'''

# Test 4: gin WITHOUT c.Set (typed closure capture)
GIN_TYPED = '''package main

import (
\t"fmt"
\t"net/http"
\t"github.com/anthropics/anthropic-sdk-go/v2"
\t"github.com/gin-gonic/gin"
\t"github.com/openai/openai-go/v4"
\t"github.com/openai/openai-go/v4/packages/param"
\t"github.com/openai/openai-go/v4/responses"
)

func main() {
\toc := openai.NewClient()
\tac := anthropic.NewClient()
\tr := gin.New()
\tr.GET("/chat", func(c *gin.Context) {
\t\tresp, err := oc.Responses.New(c.Request.Context(), responses.ResponseNewParams{
\t\t\tInput: responses.ResponseNewParamsInputUnion{OfString: param.NewOpt("hello")},
\t\t\tModel: "gpt-4.1",
\t\t})
\t\tif err == nil {
\t\t\tfmt.Fprintln(c.Writer, resp.OutputText())
\t\t}
\t\tmsg, err := ac.Messages.New(c.Request.Context(), anthropic.MessageNewParams{
\t\t\tMaxTokens: 1024,
\t\t\tModel:     anthropic.Model("claude-sonnet-4-5-20250929"),
\t\t\tMessages:  []anthropic.MessageParam{anthropic.NewUserMessage(anthropic.NewTextBlock("hello"))},
\t\t})
\t\tif err == nil {
\t\t\tfmt.Fprintln(c.Writer, msg.ID)
\t\t}
\t})
\t_ = http.ListenAndServe(":8080", r)
}
'''

# Test 5: chi router with r.Get (method value) vs r.Handle (http.Handler) + html/template
CHI_GET = '''package main

import (
\t"fmt"
\t"html/template"
\t"net/http"
\t"github.com/anthropics/anthropic-sdk-go/v2"
\t"github.com/go-chi/chi/v5"
\t"github.com/openai/openai-go/v4"
\t"github.com/openai/openai-go/v4/packages/param"
\t"github.com/openai/openai-go/v4/responses"
)

type App struct {
\topenai    *openai.Client
\tanthropic *anthropic.Client
\ttmpl      *template.Template
}

func (a *App) handlePage(w http.ResponseWriter, r *http.Request) {
\t_ = a.tmpl.Execute(w, "hello")
}
''' + COMMON_HANDLERS + '''
func main() {
\toc := openai.NewClient()
\tac := anthropic.NewClient()
\tapp := &App{
\t\topenai:    &oc,
\t\tanthropic: &ac,
\t\ttmpl:      template.Must(template.New("p").Parse("<p>{{.}}</p>")),
\t}
\tr := chi.NewRouter()
\tr.Get("/page", app.handlePage)
\tr.Get("/chat", app.handleChat)
\t_ = http.ListenAndServe(":8080", r)
}
'''

# Test 6: bare-http-anthropic (for fair Anthropic single-SDK comparison)
BARE_ANTHROPIC = '''package main

import (
\t"bytes"
\t"context"
\t"encoding/json"
\t"fmt"
\t"io"
\t"net/http"
\t"os"
)

type msg struct {
\tRole    string `json:"role"`
\tContent string `json:"content"`
}
type reqBody struct {
\tModel     string `json:"model"`
\tMaxTokens int    `json:"max_tokens"`
\tMessages  []msg  `json:"messages"`
}

func main() {
\tbody, _ := json.Marshal(reqBody{Model: "claude-sonnet-4-5-20250929", MaxTokens: 1024, Messages: []msg{{Role: "user", Content: "hello"}}})
\treq, _ := http.NewRequestWithContext(context.Background(), http.MethodPost, "https://api.anthropic.com/v1/messages", bytes.NewReader(body))
\treq.Header.Set("x-api-key", os.Getenv("ANTHROPIC_API_KEY"))
\treq.Header.Set("anthropic-version", "2023-06-01")
\treq.Header.Set("content-type", "application/json")
\tresp, err := http.DefaultClient.Do(req)
\tif err == nil {
\t\tdefer resp.Body.Close()
\t\tb, _ := io.ReadAll(resp.Body)
\t\tfmt.Println(string(b))
\t}
}
'''

# Set up one shared go.mod with openai v4.11.0, anthropic v2.23.0, gin, chi
d = BASE / "frameworks"
if d.exists():
    shutil.rmtree(d)
d.mkdir(parents=True)
subprocess.run(["go", "mod", "init", "bench/frameworks"], cwd=d, env=env, check=True, stdout=subprocess.DEVNULL)
for dep in [
    "github.com/openai/openai-go/v4@v4.11.0",
    "github.com/anthropics/anthropic-sdk-go/v2@v2.23.0",
    "github.com/gin-gonic/gin@latest",
    "github.com/go-chi/chi/v5@latest",
]:
    subprocess.run(["go", "get", dep], cwd=d, env=env, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

results = []
for name, src in [
    ("bare-anthropic-http", BARE_ANTHROPIC),
    ("handlefunc+slog", SLOG_APP),
    ("handlefunc+fmt", FMT_APP),
    ("chi-get-typed", CHI_GET),
    ("gin-typed-no-user-tpl", GIN_TYPED),
    ("gin-ctx-set-no-user-tpl", GIN_SET),
]:
    (d / f"{name}.go").write_text(src)
    subprocess.run(["go", "mod", "tidy"], cwd=d, env=env, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    subprocess.run(["go", "build", "-trimpath", "-buildvcs=false", "-o", f"bin_{name}", f"{name}.go"], cwd=d, env=env, check=True)
    subprocess.run(["go", "build", "-trimpath", "-buildvcs=false", "-ldflags=-s -w", "-o", f"bin_{name}_s", f"{name}.go"], cwd=d, env=env, check=True)
    sz = (d / f"bin_{name}").stat().st_size
    szs = (d / f"bin_{name}_s").stat().st_size
    nm = subprocess.check_output(["go", "tool", "nm", "-size", f"bin_{name}"], cwd=d, text=True)
    t_cnt = sum(1 for l in nm.splitlines() if len(l.split()) >= 4 and l.split()[2] == "T" and ("openai-go" in l.split()[3] or "anthropic-sdk-go" in l.split()[3]))
    hits = [l.split()[3] for l in nm.splitlines() if len(l.split()) >= 4 and ("(*BetaDreamService).Archive" in l.split()[3] or "(*AudioSpeechService).New" in l.split()[3])]
    rec = {"name": name, "default_bytes": sz, "stripped_bytes": szs, "sdk_t_symbols": t_cnt, "unused_service_hits": len(hits)}
    results.append(rec)
    print(f"{name:24s} | def: {sz/1e6:5.2f} MB | str: {szs/1e6:5.2f} MB | T: {t_cnt:5d} | unused: {len(hits)}", flush=True)

(d / "results.json").write_text(json.dumps(results, indent=2))
