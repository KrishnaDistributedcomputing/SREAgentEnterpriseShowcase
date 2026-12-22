targetScope = 'resourceGroup'

metadata name = 'SRE Agent Showcase MVP Workload'
metadata description = 'Deploys the 15 application fleet with MVP alerts and availability tests.'

@description('Name of the existing Azure Monitor action group.')
param actionGroupName string = 'ag-sre-mvp'

@description('Per-application slugs and p95 latency objectives in milliseconds.')
param applicationConfigurations array = [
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

@description('Name of the existing workspace-based Application Insights resource.')
param applicationInsightsName string = 'appi-sre-mvp'

@description('Availability alert and web-test settings.')
param availabilityConfiguration object = {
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

@description('Name of the existing Container Apps environment.')
param containerAppsEnvironmentName string = 'cae-sre-mvp'

@description('Container App ingress, probe, resource, and scaling settings.')
param containerAppConfiguration object = {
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

@secure()
@description('Fault-control key stored as a Container Apps secret. Override the generated MVP value for shared environments.')
param demoApiKey string = uniqueString(resourceGroup().id, deployment().name)

@description('Short environment name used in resource names and telemetry.')
@minLength(2)
@maxLength(12)
param environmentName string = 'mvp'

@description('Enable bounded fault injection in the non-production showcase.')
param isFaultInjectionEnabled bool = false

@description('Container image name and tag in the existing registry.')
param imageNameAndTag string = 'sre-showcase:latest'

@description('Azure region for application, alert, and availability resources.')
param location string = resourceGroup().location

@description('Scheduled-query alert evaluation and threshold settings.')
param logAlertConfiguration object = {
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

@description('Application slugs that receive MVP latency, error, and availability monitoring.')
param monitoredApplicationSlugs array = [
  'retail-checkout'
  'order-fulfillment'
  'payments-api'
  'banking-ledger'
]

@description('Minimum request count required before a latency or error-rate alert can fire.')
@minValue(1)
param minimumAlertRequestCount int = 20

@description('Name of the existing Azure Container Registry.')
param registryName string = take(
  toLower(replace('sremvp${uniqueString(resourceGroup().id)}', '-', '')),
  50
)

@description('Enable Azure Monitor alert rules and availability tests.')
param shouldEnableMonitoring bool = true

@description('Azure resource tags applied to every supported resource.')
param tags object = {
  application: 'sre-agent-enterprise-showcase'
  environment: environmentName
  managedBy: 'bicep'
}

@description('Name of the existing workload user-assigned managed identity.')
param workloadIdentityName string = 'id-sre-mvp'

var actionGroupActions = empty(actionGroupName)
  ? []
  : [
      {
        actionGroupId: resourceId('Microsoft.Insights/actionGroups', actionGroupName)
      }
    ]
var actionGroupIds = empty(actionGroupName)
  ? []
  : [
      resourceId('Microsoft.Insights/actionGroups', actionGroupName)
    ]
resource registry 'Microsoft.ContainerRegistry/registries@2023-11-01-preview' existing = {
  name: registryName
}

resource workloadIdentity 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' existing = {
  name: workloadIdentityName
}

resource applicationInsights 'Microsoft.Insights/components@2020-02-02' existing = {
  name: applicationInsightsName
}

resource containerAppsEnvironment 'Microsoft.App/managedEnvironments@2024-03-01' existing = {
  name: containerAppsEnvironmentName
}

resource applications 'Microsoft.App/containerApps@2024-03-01' = [
  for application in applicationConfigurations: {
    name: 'ca-${application.slug}-${environmentName}'
    location: location
    tags: union(tags, {
      service: application.slug
    })
    identity: {
      type: 'UserAssigned'
      userAssignedIdentities: {
        '${workloadIdentity.id}': {}
      }
    }
    properties: {
      managedEnvironmentId: containerAppsEnvironment.id
      configuration: {
        activeRevisionsMode: containerAppConfiguration.activeRevisionsMode
        ingress: {
          allowInsecure: containerAppConfiguration.allowInsecureIngress
          external: containerAppConfiguration.isExternalIngress
          targetPort: containerAppConfiguration.targetPort
          transport: containerAppConfiguration.ingressTransport
        }
        registries: [
          {
            identity: workloadIdentity.id
            server: registry.properties.loginServer
          }
        ]
        secrets: [
          {
            name: 'demo-api-key'
            value: demoApiKey
          }
        ]
      }
      template: {
        containers: [
          {
            name: application.slug
            image: '${registry.properties.loginServer}/${imageNameAndTag}'
            env: [
              {
                name: 'APP_SLUG'
                value: application.slug
              }
              {
                name: 'DEPLOYMENT_ENVIRONMENT'
                value: environmentName
              }
              {
                name: 'SHOWCASE_ROOT'
                value: '/workspace'
              }
              {
                name: 'ENABLE_FAULT_INJECTION'
                value: string(isFaultInjectionEnabled)
              }
              {
                name: 'DEMO_API_KEY'
                secretRef: 'demo-api-key'
              }
              {
                name: 'APPLICATIONINSIGHTS_CONNECTION_STRING'
                value: applicationInsights.properties.ConnectionString
              }
              {
                name: 'AZURE_CLIENT_ID'
                value: workloadIdentity.properties.clientId
              }
            ]
            probes: [
              {
                type: 'Liveness'
                httpGet: {
                  path: '/health/live'
                  port: containerAppConfiguration.targetPort
                  scheme: 'HTTP'
                }
                initialDelaySeconds: containerAppConfiguration.livenessInitialDelaySeconds
                periodSeconds: containerAppConfiguration.livenessPeriodSeconds
              }
              {
                type: 'Readiness'
                httpGet: {
                  path: '/health/ready'
                  port: containerAppConfiguration.targetPort
                  scheme: 'HTTP'
                }
                initialDelaySeconds: containerAppConfiguration.readinessInitialDelaySeconds
                periodSeconds: containerAppConfiguration.readinessPeriodSeconds
              }
            ]
            resources: {
              cpu: json(string(containerAppConfiguration.cpuCores))
              memory: containerAppConfiguration.memory
            }
          }
        ]
        scale: {
          maxReplicas: containerAppConfiguration.maximumReplicas
          minReplicas: containerAppConfiguration.minimumReplicas
          rules: [
            {
              name: 'http'
              http: {
                metadata: {
                  concurrentRequests: string(containerAppConfiguration.concurrentRequests)
                }
              }
            }
          ]
        }
      }
    }
  }
]

resource availabilityTests 'Microsoft.Insights/webTests@2022-06-15' = [
  for (application, index) in applicationConfigurations: if (shouldEnableMonitoring && contains(monitoredApplicationSlugs, application.slug)) {
    name: 'web-${application.slug}-${environmentName}'
    location: location
    tags: union(tags, {
      'hidden-link:${applicationInsights.id}': 'Resource'
      service: application.slug
    })
    kind: 'standard'
    properties: {
      Description: 'External readiness check for ${application.slug}.'
      Enabled: availabilityConfiguration.isEnabled
      Frequency: availabilityConfiguration.frequencySeconds
      Kind: 'standard'
      Locations: availabilityConfiguration.locations
      Name: '${application.slug} readiness'
      Request: {
        FollowRedirects: availabilityConfiguration.shouldFollowRedirects
        HttpVerb: 'GET'
        ParseDependentRequests: availabilityConfiguration.shouldParseDependentRequests
        RequestUrl: 'https://${applications[index].properties.configuration.ingress.fqdn}/health/ready'
      }
      RetryEnabled: availabilityConfiguration.isRetryEnabled
      SyntheticMonitorId: 'web-${application.slug}-${environmentName}'
      Timeout: availabilityConfiguration.timeoutSeconds
      ValidationRules: {
        ExpectedHttpStatusCode: availabilityConfiguration.expectedHttpStatusCode
        SSLCheck: availabilityConfiguration.shouldCheckSsl
        SSLCertRemainingLifetimeCheck: availabilityConfiguration.sslCertificateRemainingLifetimeDays
      }
    }
  }
]

resource availabilityAlerts 'Microsoft.Insights/metricAlerts@2018-03-01' = [
  for application in applicationConfigurations: if (shouldEnableMonitoring && contains(monitoredApplicationSlugs, application.slug)) {
    name: 'alert-${application.slug}-availability-${environmentName}'
    location: 'global'
    tags: union(tags, {
      'hidden-link:${applicationInsights.id}': 'Resource'
      'hidden-link:${resourceId('Microsoft.Insights/webtests', 'web-${application.slug}-${environmentName}')}': 'Resource'
      service: application.slug
    })
    properties: {
      actions: actionGroupActions
      autoMitigate: true
      criteria: {
        'odata.type': 'Microsoft.Azure.Monitor.WebtestLocationAvailabilityCriteria'
        componentId: applicationInsights.id
        failedLocationCount: availabilityConfiguration.failedLocationCount
        webTestId: resourceId('Microsoft.Insights/webtests', 'web-${application.slug}-${environmentName}')
      }
      description: 'Readiness availability failed from both MVP test locations for ${application.slug}.'
      enabled: availabilityConfiguration.isAlertEnabled
      evaluationFrequency: availabilityConfiguration.alertEvaluationFrequency
      scopes: [
        resourceId('Microsoft.Insights/webtests', 'web-${application.slug}-${environmentName}')
        applicationInsights.id
      ]
      severity: availabilityConfiguration.alertSeverity
      windowSize: availabilityConfiguration.alertWindowSize
    }
    dependsOn: [
      availabilityTests
    ]
  }
]

resource latencyAlerts 'Microsoft.Insights/scheduledQueryRules@2023-12-01' = [
  for application in applicationConfigurations: if (shouldEnableMonitoring && contains(monitoredApplicationSlugs, application.slug)) {
    name: 'alert-${application.slug}-latency-${environmentName}'
    location: location
    tags: union(tags, {
      service: application.slug
    })
    kind: 'LogAlert'
    properties: {
      actions: {
        actionGroups: actionGroupIds
      }
      autoMitigate: true
      checkWorkspaceAlertsStorageConfigured: false
      criteria: {
        allOf: [
          {
            dimensions: []
            failingPeriods: {
              minFailingPeriodsToAlert: logAlertConfiguration.minimumFailingPeriods
              numberOfEvaluationPeriods: logAlertConfiguration.numberOfEvaluationPeriods
            }
            operator: 'GreaterThan'
            query: 'AppRequests | where AppRoleName == "${application.slug}" | summarize RequestCount=count(), P95=percentile(DurationMs, 95) | where RequestCount >= ${minimumAlertRequestCount} and P95 > ${application.latencyObjectiveMs}'
            threshold: 0
            timeAggregation: 'Count'
          }
        ]
      }
      description: 'SRE-SHOWCASE ${application.slug} p95 latency exceeded ${application.latencyObjectiveMs} ms.'
      displayName: 'SRE-SHOWCASE ${application.slug} latency'
      enabled: logAlertConfiguration.isEnabled
      evaluationFrequency: logAlertConfiguration.evaluationFrequency
      muteActionsDuration: logAlertConfiguration.muteActionsDuration
      scopes: [
        applicationInsights.id
      ]
      severity: logAlertConfiguration.latencySeverity
      skipQueryValidation: false
      windowSize: logAlertConfiguration.windowSize
    }
  }
]

resource errorRateAlerts 'Microsoft.Insights/scheduledQueryRules@2023-12-01' = [
  for application in applicationConfigurations: if (shouldEnableMonitoring && contains(monitoredApplicationSlugs, application.slug)) {
    name: 'alert-${application.slug}-errors-${environmentName}'
    location: location
    tags: union(tags, {
      service: application.slug
    })
    kind: 'LogAlert'
    properties: {
      actions: {
        actionGroups: actionGroupIds
      }
      autoMitigate: true
      checkWorkspaceAlertsStorageConfigured: false
      criteria: {
        allOf: [
          {
            dimensions: []
            failingPeriods: {
              minFailingPeriodsToAlert: logAlertConfiguration.minimumFailingPeriods
              numberOfEvaluationPeriods: logAlertConfiguration.numberOfEvaluationPeriods
            }
            operator: 'GreaterThan'
            query: 'AppRequests | where AppRoleName == "${application.slug}" | summarize RequestCount=count(), FailedRequests=countif(Success == false) | extend ErrorRate=100.0 * FailedRequests / RequestCount | where RequestCount >= ${minimumAlertRequestCount} and ErrorRate > ${logAlertConfiguration.errorRateThresholdPercentage}'
            threshold: 0
            timeAggregation: 'Count'
          }
        ]
      }
      description: 'SRE-SHOWCASE ${application.slug} server error rate exceeded five percent.'
      displayName: 'SRE-SHOWCASE ${application.slug} errors'
      enabled: logAlertConfiguration.isEnabled
      evaluationFrequency: logAlertConfiguration.evaluationFrequency
      muteActionsDuration: logAlertConfiguration.muteActionsDuration
      scopes: [
        applicationInsights.id
      ]
      severity: logAlertConfiguration.errorSeverity
      skipQueryValidation: false
      windowSize: logAlertConfiguration.windowSize
    }
  }
]

@description('Application Insights resource ID used by the Azure SRE Agent connector.')
output applicationInsightsResourceId string = applicationInsights.id

@description('Application URLs for all 15 scenarios.')
output applicationUrls array = [
  for (application, index) in applicationConfigurations: {
    applicationUrl: 'https://${applications[index].properties.configuration.ingress.fqdn}/app'
    name: application.slug
    serviceUrl: 'https://${applications[index].properties.configuration.ingress.fqdn}'
  }
]

@description('Application slugs with alerts and availability tests enabled.')
output monitoredApplications array = monitoredApplicationSlugs
