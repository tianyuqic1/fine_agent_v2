package main

import (
	"os"

	"fine_agent_v3/backend/internal/router"
	"fine_agent_v3/backend/pkg/logger"
	"go.uber.org/zap"
)

func main() {
	addr := os.Getenv("BACKEND_ADDR")
	if addr == "" {
		addr = ":8080"
	}

	_, err := logger.Init()
	if err != nil {
		panic(err)
	}
	defer logger.Sync()

	r := router.New()
	logger.L().Info("backend_starting", zap.String("addr", addr))
	if err = r.Run(addr); err != nil {
		logger.L().Fatal("start backend failed", zap.Error(err))
	}
}
