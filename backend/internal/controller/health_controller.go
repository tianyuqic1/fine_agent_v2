package controller

import (
	"time"

	"github.com/gin-gonic/gin"

	"fine_agent_v3/backend/pkg/response"
)

type HealthController struct{}

func NewHealthController() *HealthController {
	return &HealthController{}
}

func (h *HealthController) Health(c *gin.Context) {
	response.Success(c, gin.H{
		"service": "fine-agent-backend",
		"status":  "up",
		"time":    time.Now().Format(time.RFC3339),
	})
}
