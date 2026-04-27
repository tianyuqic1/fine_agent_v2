package logic

import (
	"fmt"
	"time"

	"fine_agent_v3/backend/internal/model"
)

type InferLogic interface {
	InferSingle(req model.InferSingleReq) (*model.InferSingleResp, error)
	InferBatch(req model.InferBatchReq) (*model.InferBatchResp, error)
}

type inferLogic struct{}

func NewInferLogic() InferLogic {
	return &inferLogic{}
}

func (l *inferLogic) InferSingle(req model.InferSingleReq) (*model.InferSingleResp, error) {
	return &model.InferSingleResp{
		Label:      "unknown",
		Confidence: 0.0,
		Route:      "manual_review",
	}, nil
}

func (l *inferLogic) InferBatch(req model.InferBatchReq) (*model.InferBatchResp, error) {
	return &model.InferBatchResp{
		JobID:   fmt.Sprintf("infer_batch_%d", time.Now().Unix()),
		Status:  "PENDING",
		Message: "batch infer job accepted",
	}, nil
}
