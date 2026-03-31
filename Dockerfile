FROM public.ecr.aws/lambda/python:3.9

COPY app.py .

RUN pip install psycopg2-binary boto3

CMD ["app.lambda_handler"]
