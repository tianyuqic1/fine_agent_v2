package logic

import (
	"fmt"
	"time"

	"fine_agent_v3/backend/internal/model"
)

type TrainLogic interface {
	CreateJob(req model.CreateTrainJobReq) (*model.CreateTrainJobResp, error)
	GetJob(jobID string) (*model.GetTrainJobResp, error)
}

type trainLogic struct{}

func NewTrainLogic() TrainLogic {
	return &trainLogic{}
}

func (l *trainLogic) CreateJob(req model.CreateTrainJobReq) (*model.CreateTrainJobResp, error) {
	return &model.CreateTrainJobResp{
		JobID:   fmt.Sprintf("train_%d", time.Now().Unix()),
		Status:  "PENDING",
		Message: "train job accepted",
	}, nil
}

func (l *trainLogic) GetJob(jobID string) (*model.GetTrainJobResp, error) {
	return &model.GetTrainJobResp{
		JobID:     jobID,
		Status:    "PENDING",
		DatasetID: "unknown",
		HeadName:  "unknown",
	}, nil
}
