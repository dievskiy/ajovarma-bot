import * as cdk from 'aws-cdk-lib';
import { Construct } from 'constructs';
import * as lambda from 'aws-cdk-lib/aws-lambda';
import * as events from 'aws-cdk-lib/aws-events';
import * as targets from 'aws-cdk-lib/aws-events-targets';
import * as path from 'path';
import * as dotenv from 'dotenv';

dotenv.config({ path: path.resolve(__dirname, '../../.env') });

export class CdkStack extends cdk.Stack {
  constructor(scope: Construct, id: string, props?: cdk.StackProps) {
    super(scope, id, props);

    const ajovarmaBotLambda = new lambda.Function(this, 'AjovarmaBotLambda', {
      runtime: lambda.Runtime.PYTHON_3_9,
      handler: 'handler.handler',
      code: lambda.Code.fromAsset(
        path.join(__dirname, '../../lambda'),
        {
          bundling: {
            image: lambda.Runtime.PYTHON_3_9.bundlingImage,
            command: [
              'bash',
              '-c',
              [
                'pip install -r requirements.txt -t /asset-output',
                'cp -au . /asset-output',
              ].join(' && '),
            ],
          },
        },
      ),
      timeout: cdk.Duration.seconds(30),
      environment: {
        'TELEGRAM_BOT_TOKEN': process.env.TELEGRAM_BOT_TOKEN || '',
        'TELEGRAM_CHAT_ID': process.env.TELEGRAM_CHAT_ID || '',
        'UNIVERSAL_TOKEN': process.env.UNIVERSAL_TOKEN || '',
      },
    });

    const rule = new events.Rule(this, 'HourlyAjovarmaCheck', {
      schedule: events.Schedule.expression('rate(1 hour)'),
    });

    rule.addTarget(new targets.LambdaFunction(ajovarmaBotLambda));

    // Output the Lambda function name
    new cdk.CfnOutput(this, 'LambdaFunctionName', {
      value: ajovarmaBotLambda.functionName,
      description: 'The name of the Ajovarma Bot Lambda function',
    });
  }
}
