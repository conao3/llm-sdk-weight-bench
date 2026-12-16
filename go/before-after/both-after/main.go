package main

import (
	"context"
	"fmt"

	"github.com/anthropics/anthropic-sdk-go/v2"
	"github.com/openai/openai-go/v4"
	"github.com/openai/openai-go/v4/packages/param"
	"github.com/openai/openai-go/v4/responses"
)

func main() {

	oc := openai.NewClient()
	r, err := oc.Responses.New(context.Background(), responses.ResponseNewParams{
		Input: responses.ResponseNewParamsInputUnion{OfString: param.NewOpt("hello")},
		Model: "gpt-4.1",
	})
	if err == nil {
		fmt.Println(r.OutputText())
	}
	ac := anthropic.NewClient()
	m, err := ac.Messages.New(context.Background(), anthropic.MessageNewParams{
		MaxTokens: 1024,
		Model:     anthropic.Model("claude-sonnet-4-5-20250929"),
		Messages:  []anthropic.MessageParam{anthropic.NewUserMessage(anthropic.NewTextBlock("hello"))},
	})
	if err == nil {
		fmt.Println(m.ID)
	}
}
