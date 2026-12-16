package main

import (
	"context"
	"fmt"
	"html/template"
	"io"
	"github.com/anthropics/anthropic-sdk-go/v2"
	"github.com/openai/openai-go/v4"
	"github.com/openai/openai-go/v4/packages/param"
	"github.com/openai/openai-go/v4/responses"
)

var sink []any

func main() {
	oc := responses.NewResponseService(openai.DefaultClientOptions()...)
	ac := anthropic.NewMessageService(anthropic.DefaultClientOptions()...)
	sink = []any{&oc, &ac}
	t := template.Must(template.New("p").Parse("<p>{{.}}</p>"))
	_ = t.Execute(io.Discard, "ok")
	r, err := oc.New(context.Background(), responses.ResponseNewParams{
		Input: responses.ResponseNewParamsInputUnion{OfString: param.NewOpt("hello")},
		Model: "gpt-4.1",
	})
	if err == nil {
		fmt.Println(r.OutputText())
	}
	m, err := ac.New(context.Background(), anthropic.MessageNewParams{
		MaxTokens: 1024,
		Model:     anthropic.Model("claude-sonnet-4-5-20250929"),
		Messages:  []anthropic.MessageParam{anthropic.NewUserMessage(anthropic.NewTextBlock("hello"))},
	})
	if err == nil {
		fmt.Println(m.ID)
	}
}
