using './workload.bicep'

param actionGroupName = 'ag-sre-mvp'
param applicationConfigurations = [
  {
    latencyObjectiveMs: 450
    slug: 'retail-checkout'
  }
  {
    latencyObjectiveMs: 300
    slug: 'payments-api'
  }
  {
    latencyObjectiveMs: 500
    slug: 'inventory-service'
  }
  {
    latencyObjectiveMs: 800
    slug: 'order-fulfillment'
  }
  {
    latencyObjectiveMs: 250
    slug: 'banking-ledger'
  }
  {
    latencyObjectiveMs: 1000
    slug: 'claims-processing'
  }
  {
    latencyObjectiveMs: 600
    slug: 'patient-scheduling'
  }
  {
    latencyObjectiveMs: 700
    slug: 'airline-reservation'
  }
  {
    latencyObjectiveMs: 900
    slug: 'logistics-tracking'
  }
  {
    latencyObjectiveMs: 350
    slug: 'media-streaming'
  }
  {
    latencyObjectiveMs: 200
    slug: 'identity-access'
  }
  {
    latencyObjectiveMs: 400
    slug: 'iot-ingestion'
  }
  {
    latencyObjectiveMs: 1500
    slug: 'data-pipeline'
  }
  {
    latencyObjectiveMs: 300
    slug: 'collaboration-api'
  }
  {
    latencyObjectiveMs: 1200
    slug: 'ai-inference-gateway'
  }
]
param applicationInsightsName = 'appi-sre-mvp'
param availabilityConfiguration = {
  alertEvaluationFrequency: 'PT5M'
  alertSeverity: 1
  alertWindowSize: 'PT5M'
  expectedHttpStatusCode: 200
  failedLocationCount: 2
  frequencySeconds: 300
  isAlertEnabled: true
  isEnabled: true
  isRetryEnabled: true
  locations: [
    {
      Id: 'us-tx-sn1-azr'
    }
    {
      Id: 'us-fl-mia-edge'
    }
  ]
  shouldCheckSsl: true
  shouldFollowRedirects: false
  shouldParseDependentRequests: false
  sslCertificateRemainingLifetimeDays: 7
  timeoutSeconds: 30
}
param containerAppsEnvironmentName = 'cae-sre-mvp'
param containerAppConfiguration = {
  activeRevisionsMode: 'Single'
  allowInsecureIngress: false
  concurrentRequests: 20
  cpuCores: '0.25'
  ingressTransport: 'auto'
  isExternalIngress: true
  livenessInitialDelaySeconds: 10
  livenessPeriodSeconds: 30
  maximumReplicas: 2
  memory: '0.5Gi'
  minimumReplicas: 0
  readinessInitialDelaySeconds: 5
  readinessPeriodSeconds: 10
  targetPort: 8080
}
param demoApiKey = readEnvironmentVariable('DEMO_API_KEY')
param registryName = 'REPLACE_WITH_FOUNDATION_REGISTRY_NAME'
param workloadIdentityName = 'id-sre-mvp'
param environmentName = 'mvp'
param imageNameAndTag = 'sre-showcase:latest'
param isFaultInjectionEnabled = false
param location = 'westus2'
param logAlertConfiguration = {
  errorRateThresholdPercentage: 5
  errorSeverity: 1
  evaluationFrequency: 'PT5M'
  isEnabled: true
  latencySeverity: 2
  minimumFailingPeriods: 1
  muteActionsDuration: 'PT15M'
  numberOfEvaluationPeriods: 1
  windowSize: 'PT5M'
}
param shouldEnableMonitoring = true
param minimumAlertRequestCount = 20
param monitoredApplicationSlugs = [
  'retail-checkout'
  'order-fulfillment'
  'payments-api'
  'banking-ledger'
]
param tags = {
  application: 'sre-agent-enterprise-showcase'
  costCenter: 'REPLACE_WITH_COST_CENTER'
  environment: 'mvp'
  expiresOn: '2026-10-31'
  managedBy: 'bicep'
  owner: 'REPLACE_WITH_OWNER'
}
