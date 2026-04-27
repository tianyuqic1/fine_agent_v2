package controller

import (
	"github.com/gin-gonic/gin"

	"fine_agent_v3/backend/internal/logic"
	"fine_agent_v3/backend/internal/model"
	apperrors "fine_agent_v3/backend/pkg/errors"
	"fine_agent_v3/backend/pkg/response"
)

type InferController struct {
	logic logic.InferLogic
}

func NewInferController(inferLogic logic.InferLogic) *InferController {
	return &InferController{logic: inferLogic}
}

func (i *InferController) InferSingle(c *gin.Context) {
	var req model.InferSingleReq
	if err := c.ShouldBindJSON(&req); err != nil {
		response.Fail(c, apperrors.CodeInvalidParam, apperrors.MsgInvalidParam+": "+err.Error())
		return
	}

	resp, err := i.logic.InferSingle(req)
	if err != nil {
		response.Fail(c, apperrors.CodeInternalError, apperrors.MsgInternalError)
		return
	}

	response.Success(c, resp)
}

func (i *InferController) InferBatch(c *gin.Context) {
	var req model.InferBatchReq
	if err := c.ShouldBindJSON(&req); err != nil {
		response.Fail(c, apperrors.CodeInvalidParam, apperrors.MsgInvalidParam+": "+err.Error())
		return
	}

	resp, err := i.logic.InferBatch(req)
	if err != nil {
		response.Fail(c, apperrors.CodeInternalError, apperrors.MsgInternalError)
		return
	}

	response.Success(c, resp)
}
