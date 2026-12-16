package main

import (
	"fmt"
	"html/template"
	"net/http"
	"github.com/anthropics/anthropic-sdk-go/v2"
	"github.com/gin-gonic/gin"
	"github.com/openai/openai-go/v4"
	"github.com/openai/openai-go/v4/packages/param"
	"github.com/openai/openai-go/v4/responses"
)

func main() {
	oc := openai.NewClient()
	ac := anthropic.NewClient()
	r := gin.New()
	r.SetHTMLTemplate(template.Must(template.New("p").Parse("<p>{{.}}</p>")))
	r.Use(func(c *gin.Context) {
		c.Set("openai", &oc)
		c.Set("anthropic", &ac)
		c.Next()
	})
	r.GET("/page", func(c *gin.Context) { c.HTML(http.StatusOK, "p", "hello") })
	r.GET("/chat", func(c *gin.Context) {
		o := c.MustGet("openai").(*openai.Client)
		resp, err := o.Responses.New(c.Request.Context(), responses.ResponseNewParams{
			Input: responses.ResponseNewParamsInputUnion{OfString: param.NewOpt("hello")},
			Model: "gpt-4.1",
		})
		if err == nil {
			fmt.Fprintln(c.Writer, resp.OutputText())
		}
		a := c.MustGet("anthropic").(*anthropic.Client)
		msg, err := a.Messages.New(c.Request.Context(), anthropic.MessageNewParams{
			MaxTokens: 1024,
			Model:     anthropic.Model("claude-sonnet-4-5-20250929"),
			Messages:  []anthropic.MessageParam{anthropic.NewUserMessage(anthropic.NewTextBlock("hello"))},
		})
		if err == nil {
			fmt.Fprintln(c.Writer, msg.ID)
		}
	})
	_ = http.ListenAndServe(":8080", r)
}
