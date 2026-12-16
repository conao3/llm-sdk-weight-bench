package main

import (
	"context"
	"io"
	"net/http"
	"net/http/httptest"
	"testing"

	"github.com/anthropics/anthropic-sdk-go/v2"
	aopt "github.com/anthropics/anthropic-sdk-go/v2/option"
	"github.com/openai/openai-go/v4"
	oopt "github.com/openai/openai-go/v4/option"
	"github.com/openai/openai-go/v4/packages/param"
	"github.com/openai/openai-go/v4/responses"
)

type captured struct {
	Method string
	Path   string
	Auth   string
	APIKey string
	Ver    string
	CType  string
	Body   string
}

func captureServer(t *testing.T, respJSON string, out *captured) *httptest.Server {
	t.Helper()
	return httptest.NewTLSServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		b, _ := io.ReadAll(r.Body)
		*out = captured{
			Method: r.Method,
			Path:   r.URL.Path,
			Auth:   r.Header.Get("Authorization"),
			APIKey: r.Header.Get("x-api-key"),
			Ver:    r.Header.Get("anthropic-version"),
			CType:  r.Header.Get("Content-Type"),
			Body:   string(b),
		}
		w.Header().Set("Content-Type", "application/json")
		_, _ = w.Write([]byte(respJSON))
	}))
}

func TestOpenAIDirectEquivalence(t *testing.T) {
	t.Setenv("OPENAI_API_KEY", "sk-test-123")
	var viaClient, viaDirect captured
	fakeResp := `{"id":"resp_1","object":"response","status":"completed","output":[]}`

	s1 := captureServer(t, fakeResp, &viaClient)
	defer s1.Close()
	c := openai.NewClient(oopt.WithBaseURL(s1.URL), oopt.WithHTTPClient(s1.Client()))
	_, err := c.Responses.New(context.Background(), responses.ResponseNewParams{
		Input: responses.ResponseNewParamsInputUnion{OfString: param.NewOpt("hello")},
		Model: "gpt-4.1",
	})
	if err != nil {
		t.Fatalf("client err: %v", err)
	}

	s2 := captureServer(t, fakeResp, &viaDirect)
	defer s2.Close()
	opts := append(openai.DefaultClientOptions(), oopt.WithBaseURL(s2.URL), oopt.WithHTTPClient(s2.Client()))
	svc := responses.NewResponseService(opts...)
	_, err = svc.New(context.Background(), responses.ResponseNewParams{
		Input: responses.ResponseNewParamsInputUnion{OfString: param.NewOpt("hello")},
		Model: "gpt-4.1",
	})
	if err != nil {
		t.Fatalf("direct err: %v", err)
	}

	t.Logf("OpenAI client: %+v", viaClient)
	t.Logf("OpenAI direct: %+v", viaDirect)
	if viaClient != viaDirect {
		t.Fatalf("mismatch!\nclient=%+v\ndirect=%+v", viaClient, viaDirect)
	}
}

func TestAnthropicDirectEquivalence(t *testing.T) {
	t.Setenv("ANTHROPIC_API_KEY", "sk-ant-test-456")
	var viaClient, viaDirect captured
	fakeResp := `{"id":"msg_1","type":"message","role":"assistant","content":[]}`

	s1 := captureServer(t, fakeResp, &viaClient)
	defer s1.Close()
	c := anthropic.NewClient(aopt.WithBaseURL(s1.URL), aopt.WithHTTPClient(s1.Client()))
	_, err := c.Messages.New(context.Background(), anthropic.MessageNewParams{
		MaxTokens: 1024,
		Model:     anthropic.Model("claude-sonnet-4-5-20250929"),
		Messages:  []anthropic.MessageParam{anthropic.NewUserMessage(anthropic.NewTextBlock("hello"))},
	})
	if err != nil {
		t.Fatalf("client err: %v", err)
	}

	s2 := captureServer(t, fakeResp, &viaDirect)
	defer s2.Close()
	opts := append(anthropic.DefaultClientOptions(), aopt.WithBaseURL(s2.URL), aopt.WithHTTPClient(s2.Client()))
	svc := anthropic.NewMessageService(opts...)
	_, err = svc.New(context.Background(), anthropic.MessageNewParams{
		MaxTokens: 1024,
		Model:     anthropic.Model("claude-sonnet-4-5-20250929"),
		Messages:  []anthropic.MessageParam{anthropic.NewUserMessage(anthropic.NewTextBlock("hello"))},
	})
	if err != nil {
		t.Fatalf("direct err: %v", err)
	}

	t.Logf("Anthropic client: %+v", viaClient)
	t.Logf("Anthropic direct: %+v", viaDirect)
	if viaClient != viaDirect {
		t.Fatalf("mismatch!\nclient=%+v\ndirect=%+v", viaClient, viaDirect)
	}
}
