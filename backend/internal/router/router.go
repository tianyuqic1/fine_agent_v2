package router

import (
	"github.com/gin-gonic/gin"

	"fine_agent_v3/backend/internal/controller"
	"fine_agent_v3/backend/internal/logic"
	"fine_agent_v3/backend/internal/middleware"
)

func New() *gin.Engine {
	r := gin.New()
	r.Use(middleware.TraceID(), middleware.RequestLogger(), middleware.Recovery())

	healthController := controller.NewHealthController()
	datasetController := controller.NewDatasetController(logic.NewDatasetLogic())
	trainController := controller.NewTrainController(logic.NewTrainLogic())
	inferController := controller.NewInferController(logic.NewInferLogic())
	reviewController := controller.NewReviewController(logic.NewReviewLogic())

	api := r.Group("/api")
	{
		api.GET("/health", healthController.Health)

		datasets := api.Group("/datasets")
		{
			datasets.POST("/upload", datasetController.Upload)
		}

		train := api.Group("/train")
		{
			train.POST("/jobs", trainController.CreateJob)
			train.GET("/jobs/:id", trainController.GetJob)
		}

		infer := api.Group("/infer")
		{
			infer.POST("/single", inferController.InferSingle)
			infer.POST("/batch", inferController.InferBatch)
		}

		review := api.Group("/review")
		{
			review.GET("/tasks", reviewController.ListTasks)
			review.POST("/tasks/:id/resolve", reviewController.ResolveTask)
		}
	}

	return r
}
