package main

import (
	"context"
	"fmt"
	"html/template"
	"net/http"
	"github.com/anthropics/anthropic-sdk-go/v2"
	"github.com/openai/openai-go/v4"
	"github.com/openai/openai-go/v4/packages/param"
	"github.com/openai/openai-go/v4/responses"
)

type openaiKey struct{}
type anthropicKey struct{}

func main() {
	oc := openai.NewClient()
	ac := anthropic.NewClient()
	tmpl := template.Must(template.New("p").Parse("<p>{{.}}</p>"))

	mux := http.NewServeMux()
	mux.HandleFunc("/page", func(w http.ResponseWriter, r *http.Request) {
		_ = tmpl.Execute(w, "hello")
	})
	mux.HandleFunc("/chat", func(w http.ResponseWriter, r *http.Request) {
		c := r.Context().Value(openaiKey{}).(*openai.Client)
		resp, err := c.Responses.New(r.Context(), responses.ResponseNewParams{
			Input: responses.ResponseNewParamsInputUnion{OfString: param.NewOpt("hello")},
			Model: "gpt-4.1",
		})
		if err == nil {
			fmt.Fprintln(w, resp.OutputText())
		}
		a := r.Context().Value(anthropicKey{}).(*anthropic.Client)
		msg, err := a.Messages.New(r.Context(), anthropic.MessageNewParams{
			MaxTokens: 1024,
			Model:     anthropic.Model("claude-sonnet-4-5-20250929"),
			Messages:  []anthropic.MessageParam{anthropic.NewUserMessage(anthropic.NewTextBlock("hello"))},
		})
		if err == nil {
			fmt.Fprintln(w, msg.ID)
		}
	})

	wrapped := http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		ctx := context.WithValue(r.Context(), openaiKey{}, &oc)
		ctx = context.WithValue(ctx, anthropicKey{}, &ac)
		mux.ServeHTTP(w, r.WithContext(ctx))
	})
	_ = http.ListenAndServe(":8080", wrapped)
}
