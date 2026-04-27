package controller

import (
	"strconv"

	"github.com/gin-gonic/gin"

	"fine_agent_v3/backend/internal/logic"
	"fine_agent_v3/backend/internal/model"
	apperrors "fine_agent_v3/backend/pkg/errors"
	"fine_agent_v3/backend/pkg/response"
)

type ReviewController struct {
	logic logic.ReviewLogic
}

func NewReviewController(reviewLogic logic.ReviewLogic) *ReviewController {
	return &ReviewController{logic: reviewLogic}
}

func (r *ReviewController) ListTasks(c *gin.Context) {
	page, _ := strconv.Atoi(c.DefaultQuery("page", "1"))
	size, _ := strconv.Atoi(c.DefaultQuery("size", "20"))

	req := model.ListReviewTasksReq{
		Status: c.Query("status"),
		Page:   page,
		Size:   size,
	}
	resp, err := r.logic.ListTasks(req)
	if err != nil {
		response.Fail(c, apperrors.CodeInternalError, apperrors.MsgInternalError)
		return
	}

	response.Success(c, resp)
}

func (r *ReviewController) ResolveTask(c *gin.Context) {
	taskID := c.Param("id")
	if taskID == "" {
		response.Fail(c, apperrors.CodeInvalidParam, "missing task id")
		return
	}

	var req model.ResolveReviewTaskReq
	if err := c.ShouldBindJSON(&req); err != nil {
		response.Fail(c, apperrors.CodeInvalidParam, apperrors.MsgInvalidParam+": "+err.Error())
		return
	}

	resp, err := r.logic.ResolveTask(taskID, req)
	if err != nil {
		response.Fail(c, apperrors.CodeInternalError, apperrors.MsgInternalError)
		return
	}

	response.Success(c, resp)
}
