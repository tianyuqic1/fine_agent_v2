package model

type UploadDatasetReq struct {
	DatasetName string `json:"dataset_name" binding:"required"`
	DatasetPath string `json:"dataset_path" binding:"required"`
	Format      string `json:"format" binding:"required"`
}

type UploadDatasetResp struct {
	DatasetID   string `json:"dataset_id"`
	DatasetName string `json:"dataset_name"`
	Status      string `json:"status"`
}
