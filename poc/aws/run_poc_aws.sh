#!/usr/bin/env bash
# PoC PI-4B na AWS EMR Serverless (Apache Spark) — provisionamento e tear-down.
# Uso:  bash run_poc_aws.sh provision   |   bash run_poc_aws.sh teardown
# Pré-requisitos: AWS CLI v2 autenticado (ex.: SSO) no profile abaixo.
set -euo pipefail

# ----------------------- CONFIG (edite) ----------------------- #
PROFILE="${AWS_PROFILE:-default}"
REGION="${AWS_REGION:-us-east-1}"
ACCOUNT_ID="<AWS_ACCOUNT_ID>"          # ex.: 123456789012
BUCKET="infomach-pi4b-poc-${ACCOUNT_ID}"
ROLE="infomach-pi4b-poc-emr"
APP_NAME="infomach-pi4b-poc"
RELEASE="emr-7.5.0"
HERE="$(cd "$(dirname "$0")" && pwd)"
# -------------------------------------------------------------- #

provision() {
  echo ">> bucket + uploads"
  aws s3api create-bucket --bucket "$BUCKET" --region "$REGION" --profile "$PROFILE" || true
  aws s3api put-public-access-block --bucket "$BUCKET" --profile "$PROFILE" \
    --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
  aws s3 cp ./tickets.csv "s3://$BUCKET/input/tickets.csv" --profile "$PROFILE"
  aws s3 cp ../pipeline_temas.py "s3://$BUCKET/scripts/pipeline_temas.py" --profile "$PROFILE"

  echo ">> IAM role"
  aws iam create-role --role-name "$ROLE" \
    --assume-role-policy-document "file://$HERE/trust-emr.json" --profile "$PROFILE" || true
  aws iam put-role-policy --role-name "$ROLE" --policy-name s3-bucket-access \
    --policy-document "file://$HERE/policy-s3.json" --profile "$PROFILE"

  echo ">> aplicação EMR Serverless"
  APP_ID=$(aws emr-serverless create-application --name "$APP_NAME" \
    --release-label "$RELEASE" --type SPARK --profile "$PROFILE" --region "$REGION" \
    --query 'applicationId' --output text)
  echo "$APP_ID" > "$HERE/.app_id"

  echo ">> submetendo job"
  JOB_ID=$(aws emr-serverless start-job-run --application-id "$APP_ID" \
    --execution-role-arn "arn:aws:iam::${ACCOUNT_ID}:role/${ROLE}" --name pi4b-temas-recorrentes \
    --job-driver "{\"sparkSubmit\":{\"entryPoint\":\"s3://$BUCKET/scripts/pipeline_temas.py\",\"entryPointArguments\":[\"s3://$BUCKET/input/tickets.csv\",\"s3://$BUCKET/output\",\"12\"],\"sparkSubmitParameters\":\"--conf spark.sql.legacy.timeParserPolicy=LEGACY --conf spark.executor.cores=4 --conf spark.executor.memory=8g --conf spark.driver.cores=2 --conf spark.driver.memory=8g --conf spark.executor.instances=3\"}}" \
    --configuration-overrides "{\"monitoringConfiguration\":{\"s3MonitoringConfiguration\":{\"logUri\":\"s3://$BUCKET/logs/\"}}}" \
    --profile "$PROFILE" --region "$REGION" --query 'jobRunId' --output text)
  echo "$JOB_ID" > "$HERE/.job_id"
  echo "job=$JOB_ID — acompanhe com: aws emr-serverless get-job-run --application-id $APP_ID --job-run-id $JOB_ID --profile $PROFILE --region $REGION"
}

teardown() {
  APP_ID=$(cat "$HERE/.app_id" 2>/dev/null || echo "")
  if [ -n "$APP_ID" ]; then
    aws emr-serverless stop-application --application-id "$APP_ID" --profile "$PROFILE" --region "$REGION" || true
    sleep 20
    aws emr-serverless delete-application --application-id "$APP_ID" --profile "$PROFILE" --region "$REGION" || true
  fi
  aws iam delete-role-policy --role-name "$ROLE" --policy-name s3-bucket-access --profile "$PROFILE" || true
  aws iam delete-role --role-name "$ROLE" --profile "$PROFILE" || true
  aws s3 rm "s3://$BUCKET" --recursive --profile "$PROFILE" || true
  aws s3api delete-bucket --bucket "$BUCKET" --profile "$PROFILE" || true
  echo "tear-down concluído."
}

case "${1:-}" in
  provision) provision ;;
  teardown)  teardown ;;
  *) echo "uso: $0 provision|teardown"; exit 1 ;;
esac
