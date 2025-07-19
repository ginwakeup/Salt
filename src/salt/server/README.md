# Server
The Server component exposes a gRPC server that is used by Users to upload built workflow artifacts.

The server exposes few endpoints to manage workflow artifacts, and can be configured to use
different storage solutions as a backend, which are finally polled by workers to grab code to execute.