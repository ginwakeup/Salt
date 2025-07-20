./codegen_workflow_service
cd ../
docker-compose down salt_workflow_service
docker-compose build salt_workflow_service
docker-compose up salt_workflow_service
