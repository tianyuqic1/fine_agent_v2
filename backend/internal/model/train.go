package model

type CreateTrainJobReq struct {
	DatasetID string `json:"dataset_id" binding:"required"`
	HeadName  string `json:"head_name" binding:"required"`
	ConfigRef string `json:"config_ref" binding:"required"`
}

type CreateTrainJobResp struct {
	JobID   string `json:"job_id"`
	Status  string `json:"status"`
	Message string `json:"message"`
}

type GetTrainJobResp struct {
	JobID     string `json:"job_id"`
	Status    string `json:"status"`
	DatasetID string `json:"dataset_id"`
	HeadName  string `json:"head_name"`
}
