package middleware

import (
	"github.com/gin-gonic/gin"
	"go.uber.org/zap"

	apperrors "fine_agent_v3/backend/pkg/errors"
	"fine_agent_v3/backend/pkg/logger"
	"fine_agent_v3/backend/pkg/response"
)

func Recovery() gin.HandlerFunc {
	return gin.CustomRecovery(func(c *gin.Context, rec interface{}) {
		traceID := ""
		if v, ok := c.Get("trace_id"); ok {
			if id, okCast := v.(string); okCast {
				traceID = id
			}
		}

		logger.L().Error("panic_recovered",
			zap.String("trace_id", traceID),
			zap.Any("panic", rec),
			zap.String("method", c.Request.Method),
			zap.String("path", c.FullPath()),
		)
		response.Fail(c, apperrors.CodeInternalError, apperrors.MsgInternalError)
		c.Abort()
	})
}
