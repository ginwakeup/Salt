cd ../
docker-compose down salt_workflow_worker
docker-compose build salt_workflow_worker
docker-compose up salt_workflow_worker
