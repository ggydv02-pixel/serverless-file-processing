# Serverless File Processing on AWS

Upload a CSV to S3 and its row count and size are saved in DynamoDB.

## Architecture

S3 -> SQS -> Lambda -> DynamoDB

After 3 failed attempts: SQS -> DLQ -> CloudWatch alarm -> SNS email

## Tools

AWS (S3, SQS, Lambda, DynamoDB, SNS, CloudWatch, IAM), Terraform, Python, GitHub Actions

## Deploy

    cd infra
    terraform init
    terraform apply -var="email=you@example.com"

Confirm the SNS subscription email after deploying.

## Design decisions

- SQS buffers uploads and retries failed messages.
- A dead-letter queue keeps bad files for inspection.
- Only failed messages in a batch are retried.
- The Lambda role is limited to the resources it uses.

## Failure test

Uploading an invalid UTF-8 file caused 3 failed attempts, then the message moved to the DLQ and the alarm fired.

## Clean up

    terraform destroy -var="email=you@example.com"
