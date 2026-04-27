package response

import "github.com/gin-gonic/gin"

type Body struct {
	Code    int         `json:"code"`
	Message string      `json:"message"`
	Data    interface{} `json:"data"`
	TraceID string      `json:"trace_id"`
}

func Success(c *gin.Context, data interface{}) {
	c.JSON(200, Body{
		Code:    0,
		Message: "ok",
		Data:    data,
		TraceID: traceIDFromContext(c),
	})
}

func Fail(c *gin.Context, code int, message string) {
	c.JSON(200, Body{
		Code:    code,
		Message: message,
		Data:    map[string]interface{}{},
		TraceID: traceIDFromContext(c),
	})
}

func traceIDFromContext(c *gin.Context) string {
	v, ok := c.Get("trace_id")
	if !ok {
		return ""
	}
	traceID, _ := v.(string)
	return traceID
}
