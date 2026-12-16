package main

import (
	"context"
	"fmt"

	"github.com/openai/openai-go/v4"
	"github.com/openai/openai-go/v4/packages/param"
	"github.com/openai/openai-go/v4/responses"
)

func main() {

	c := openai.NewClient()
	r, err := c.Responses.New(context.Background(), responses.ResponseNewParams{
		Input: responses.ResponseNewParamsInputUnion{OfString: param.NewOpt("hello")},
		Model: "gpt-4.1",
	})
	if err == nil {
		fmt.Println(r.OutputText())
	}
}
