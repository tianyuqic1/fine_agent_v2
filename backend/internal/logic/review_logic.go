package logic

import "fine_agent_v3/backend/internal/model"

type ReviewLogic interface {
	ListTasks(req model.ListReviewTasksReq) (*model.ListReviewTasksResp, error)
	ResolveTask(taskID string, req model.ResolveReviewTaskReq) (*model.ResolveReviewTaskResp, error)
}

type reviewLogic struct{}

func NewReviewLogic() ReviewLogic {
	return &reviewLogic{}
}

func (l *reviewLogic) ListTasks(req model.ListReviewTasksReq) (*model.ListReviewTasksResp, error) {
	return &model.ListReviewTasksResp{
		Items: []model.ReviewTask{},
		Total: 0,
	}, nil
}

func (l *reviewLogic) ResolveTask(taskID string, req model.ResolveReviewTaskReq) (*model.ResolveReviewTaskResp, error) {
	return &model.ResolveReviewTaskResp{
		TaskID: taskID,
		Status: "RESOLVED",
	}, nil
}
