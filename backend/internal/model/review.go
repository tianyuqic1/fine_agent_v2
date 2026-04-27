package model

type ListReviewTasksReq struct {
	Status string `form:"status"`
	Page   int    `form:"page"`
	Size   int    `form:"size"`
}

type ReviewTask struct {
	TaskID      string  `json:"task_id"`
	ImagePath   string  `json:"image_path"`
	DatasetID   string  `json:"dataset_id"`
	PredictTop1 string  `json:"predict_top1"`
	Confidence  float64 `json:"confidence"`
	Status      string  `json:"status"`
}

type ListReviewTasksResp struct {
	Items []ReviewTask `json:"items"`
	Total int          `json:"total"`
}

type ResolveReviewTaskReq struct {
	FinalLabel string `json:"final_label" binding:"required"`
	Comment    string `json:"comment"`
}

type ResolveReviewTaskResp struct {
	TaskID string `json:"task_id"`
	Status string `json:"status"`
}
