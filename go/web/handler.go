package main

import (
	"fmt"
	"html/template"
	"net/http"
	"github.com/anthropics/anthropic-sdk-go/v2"
	"github.com/openai/openai-go/v4"
	"github.com/openai/openai-go/v4/packages/param"
	"github.com/openai/openai-go/v4/responses"
)

type App struct {
	openai    *openai.Client
	anthropic *anthropic.Client
	tmpl      *template.Template
}

func (a *App) handlePage(w http.ResponseWriter, r *http.Request) {
	_ = a.tmpl.Execute(w, "hello")
}

func (a *App) handleChat(w http.ResponseWriter, r *http.Request) {
	resp, err := a.openai.Responses.New(r.Context(), responses.ResponseNewParams{
		Input: responses.ResponseNewParamsInputUnion{OfString: param.NewOpt("hello")},
		Model: "gpt-4.1",
	})
	if err == nil {
		fmt.Fprintln(w, resp.OutputText())
	}
	msg, err := a.anthropic.Messages.New(r.Context(), anthropic.MessageNewParams{
		MaxTokens: 1024,
		Model:     anthropic.Model("claude-sonnet-4-5-20250929"),
		Messages:  []anthropic.MessageParam{anthropic.NewUserMessage(anthropic.NewTextBlock("hello"))},
	})
	if err == nil {
		fmt.Fprintln(w, msg.ID)
	}
}

func (a *App) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	switch r.URL.Path {
	case "/page":
		a.handlePage(w, r)
	case "/chat":
		a.handleChat(w, r)
	default:
		http.NotFound(w, r)
	}
}

func main() {
	oc := openai.NewClient()
	ac := anthropic.NewClient()
	app := &App{
		openai:    &oc,
		anthropic: &ac,
		tmpl:      template.Must(template.New("p").Parse("<p>{{.}}</p>")),
	}
	_ = http.ListenAndServe(":8080", app)
}
