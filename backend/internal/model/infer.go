package model

type InferSingleReq struct {
	ImagePath string `json:"image_path" binding:"required"`
	DatasetID string `json:"dataset_id" binding:"required"`
	HeadName  string `json:"head_name" binding:"required"`
}

type InferSingleResp struct {
	Label      string  `json:"label"`
	Confidence float64 `json:"confidence"`
	Route      string  `json:"route"`
}

type InferBatchReq struct {
	InputDir  string `json:"input_dir" binding:"required"`
	DatasetID string `json:"dataset_id" binding:"required"`
	HeadName  string `json:"head_name" binding:"required"`
}

type InferBatchResp struct {
	JobID   string `json:"job_id"`
	Status  string `json:"status"`
	Message string `json:"message"`
}
