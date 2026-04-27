package controller

import (
	"github.com/gin-gonic/gin"

	"fine_agent_v3/backend/internal/logic"
	"fine_agent_v3/backend/internal/model"
	apperrors "fine_agent_v3/backend/pkg/errors"
	"fine_agent_v3/backend/pkg/response"
)

type TrainController struct {
	logic logic.TrainLogic
}

func NewTrainController(trainLogic logic.TrainLogic) *TrainController {
	return &TrainController{logic: trainLogic}
}

func (t *TrainController) CreateJob(c *gin.Context) {
	var req model.CreateTrainJobReq
	if err := c.ShouldBindJSON(&req); err != nil {
		response.Fail(c, apperrors.CodeInvalidParam, apperrors.MsgInvalidParam+": "+err.Error())
		return
	}

	resp, err := t.logic.CreateJob(req)
	if err != nil {
		response.Fail(c, apperrors.CodeInternalError, apperrors.MsgInternalError)
		return
	}

	response.Success(c, resp)
}

func (t *TrainController) GetJob(c *gin.Context) {
	jobID := c.Param("id")
	if jobID == "" {
		response.Fail(c, apperrors.CodeInvalidParam, "missing job id")
		return
	}

	resp, err := t.logic.GetJob(jobID)
	if err != nil {
		response.Fail(c, apperrors.CodeInternalError, apperrors.MsgInternalError)
		return
	}

	response.Success(c, resp)
}
