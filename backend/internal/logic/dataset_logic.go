package logic

import (
	"fmt"
	"time"

	"fine_agent_v3/backend/internal/model"
)

type DatasetLogic interface {
	Upload(req model.UploadDatasetReq) (*model.UploadDatasetResp, error)
}

type datasetLogic struct{}

func NewDatasetLogic() DatasetLogic {
	return &datasetLogic{}
}

func (l *datasetLogic) Upload(req model.UploadDatasetReq) (*model.UploadDatasetResp, error) {
	return &model.UploadDatasetResp{
		DatasetID:   fmt.Sprintf("ds_%d", time.Now().Unix()),
		DatasetName: req.DatasetName,
		Status:      "UPLOADED",
	}, nil
}
