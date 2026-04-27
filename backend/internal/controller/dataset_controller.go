package controller

import (
	"github.com/gin-gonic/gin"

	"fine_agent_v3/backend/internal/logic"
	"fine_agent_v3/backend/internal/model"
	apperrors "fine_agent_v3/backend/pkg/errors"
	"fine_agent_v3/backend/pkg/response"
)

type DatasetController struct {
	logic logic.DatasetLogic
}

func NewDatasetController(datasetLogic logic.DatasetLogic) *DatasetController {
	return &DatasetController{logic: datasetLogic}
}

func (d *DatasetController) Upload(c *gin.Context) {
	var req model.UploadDatasetReq
	if err := c.ShouldBindJSON(&req); err != nil {
		response.Fail(c, apperrors.CodeInvalidParam, apperrors.MsgInvalidParam+": "+err.Error())
		return
	}

	resp, err := d.logic.Upload(req)
	if err != nil {
		response.Fail(c, apperrors.CodeInternalError, apperrors.MsgInternalError)
		return
	}

	response.Success(c, resp)
}
