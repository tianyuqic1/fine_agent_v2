package logger

import (
	"sync"

	"go.uber.org/zap"
	"go.uber.org/zap/zapcore"
)

var (
	global *zap.Logger
	once   sync.Once
)

func Init() (*zap.Logger, error) {
	var initErr error
	once.Do(func() {
		cfg := zap.NewProductionConfig()
		cfg.Encoding = "json"
		cfg.EncoderConfig.TimeKey = "time"
		cfg.EncoderConfig.LevelKey = "level"
		cfg.EncoderConfig.MessageKey = "msg"
		cfg.EncoderConfig.CallerKey = "caller"
		cfg.EncoderConfig.EncodeTime = zapcore.ISO8601TimeEncoder
		cfg.EncoderConfig.EncodeLevel = zapcore.LowercaseLevelEncoder

		global, initErr = cfg.Build(zap.AddCaller(), zap.AddCallerSkip(1))
	})
	if initErr != nil {
		return nil, initErr
	}
	return global, nil
}

func L() *zap.Logger {
	if global == nil {
		logger, err := Init()
		if err != nil {
			return zap.NewNop()
		}
		return logger
	}
	return global
}

func Sync() {
	_ = L().Sync()
}
