targetScope = 'subscription'

metadata name = 'SRE Agent Showcase MVP Foundation'
metadata description = 'Creates the resource group, cost budget, and shared Azure platform resources.'

@description('Email address that receives Azure Monitor notifications. No action group is created when omitted.')
param alertEmail string?

@description('Short name displayed for the Azure Monitor action group.')
@minLength(1)
@maxLength(12)
param actionGroupShortName string

@description('Application Insights telemetry sampling percentage.')
@minValue(0)
@maxValue(100)
param applicationInsightsSamplingPercentage int

@description('Monthly MVP budget amount in the subscription billing currency.')
@minValue(1)
param budgetAmount int

@description('Actual-cost percentage that triggers the first budget notification.')
@minValue(1)
@maxValue(1000)
param budgetActualFirstThreshold int

@description('First day of the budget period in YYYY-MM-DD format.')
param budgetStartDate string

@description('Email addresses that receive cost budget notifications. No budget is created when empty.')
param budgetContactEmails array

@description('Actual-cost percentage that triggers the final budget notification.')
@minValue(1)
@maxValue(1000)
param budgetActualFinalThreshold int

@description('Actual-cost percentage that triggers the second budget notification.')
@minValue(1)
@maxValue(1000)
param budgetActualSecondThreshold int

@description('Forecasted-cost percentage that triggers the budget notification.')
@minValue(1)
@maxValue(1000)
param budgetForecastThreshold int

@description('Short environment name used in resource names.')
@minLength(2)
@maxLength(12)
param environmentName string

@description('Azure region for the resource group and platform resources.')
param location string

@description('Log Analytics retention period in days.')
@minValue(30)
param logRetentionDays int

@description('Log Analytics workspace pricing tier.')
param logAnalyticsSkuName string

@description('Name of the resource group that contains the showcase.')
param resourceGroupName string

@description('Azure Container Registry pricing tier.')
param registrySkuName string

@description('Short prefix used in resource names.')
@minLength(2)
@maxLength(12)
param resourcePrefix string

@description('Create a resource-group-scoped monthly cost budget when contact emails are supplied.')
param shouldCreateBudget bool

@description('Enable public network access for telemetry ingestion.')
param shouldEnablePublicTelemetryIngestion bool

@description('Enable public network access for telemetry queries.')
param shouldEnablePublicTelemetryQuery bool

@description('Enable public network access for the container registry.')
param shouldEnableRegistryPublicNetworkAccess bool

@description('Enable zone redundancy for the container registry when the selected SKU and region support it.')
param shouldEnableRegistryZoneRedundancy bool

@description('Azure resource tags applied to every supported resource.')
param tags object

resource showcaseResourceGroup 'Microsoft.Resources/resourceGroups@2024-03-01' = {
  name: resourceGroupName
  location: location
  tags: tags
}

resource budget 'Microsoft.Consumption/budgets@2023-05-01' = if (shouldCreateBudget && !empty(budgetContactEmails)) {
  name: 'budget-${resourcePrefix}-${environmentName}'
  properties: {
    amount: budgetAmount
    category: 'Cost'
    filter: {
      dimensions: {
        name: 'ResourceGroupName'
        operator: 'In'
        values: [
          resourceGroupName
        ]
      }
    }
    notifications: {
      Actual_50_Percent: {
        contactEmails: budgetContactEmails
        contactGroups: []
        contactRoles: []
        enabled: true
        operator: 'GreaterThanOrEqualTo'
        threshold: budgetActualFirstThreshold
        thresholdType: 'Actual'
      }
      Actual_75_Percent: {
        contactEmails: budgetContactEmails
        contactGroups: []
        contactRoles: []
        enabled: true
        operator: 'GreaterThanOrEqualTo'
        threshold: budgetActualSecondThreshold
        thresholdType: 'Actual'
      }
      Forecast_90_Percent: {
        contactEmails: budgetContactEmails
        contactGroups: []
        contactRoles: []
        enabled: true
        operator: 'GreaterThanOrEqualTo'
        threshold: budgetForecastThreshold
        thresholdType: 'Forecasted'
      }
      Actual_100_Percent: {
        contactEmails: budgetContactEmails
        contactGroups: []
        contactRoles: []
        enabled: true
        operator: 'GreaterThanOrEqualTo'
        threshold: budgetActualFinalThreshold
        thresholdType: 'Actual'
      }
    }
    timeGrain: 'Monthly'
    timePeriod: {
      startDate: budgetStartDate
    }
  }
}

module platform './modules/platform.bicep' = {
  name: 'platform-${environmentName}'
  scope: showcaseResourceGroup
  params: {
    actionGroupShortName: actionGroupShortName
    alertEmail: alertEmail
    applicationInsightsSamplingPercentage: applicationInsightsSamplingPercentage
    environmentName: environmentName
    location: location
    logRetentionDays: logRetentionDays
    logAnalyticsSkuName: logAnalyticsSkuName
    registrySkuName: registrySkuName
    resourcePrefix: resourcePrefix
    shouldEnablePublicTelemetryIngestion: shouldEnablePublicTelemetryIngestion
    shouldEnablePublicTelemetryQuery: shouldEnablePublicTelemetryQuery
    shouldEnableRegistryPublicNetworkAccess: shouldEnableRegistryPublicNetworkAccess
    shouldEnableRegistryZoneRedundancy: shouldEnableRegistryZoneRedundancy
    tags: tags
  }
}

@description('Resource ID of the optional Azure Monitor action group.')
output actionGroupResourceId string? = platform.outputs.actionGroupResourceId

@description('Resource name of the optional Azure Monitor action group.')
output actionGroupResourceName string? = platform.outputs.actionGroupResourceName

@description('Application ID used by the Azure SRE Agent Application Insights connector.')
output applicationInsightsAppId string = platform.outputs.applicationInsightsAppId

@description('Application Insights resource ID.')
output applicationInsightsResourceId string = platform.outputs.applicationInsightsResourceId

@description('Application Insights resource name.')
output applicationInsightsResourceName string = platform.outputs.applicationInsightsResourceName

@description('Container Apps environment resource name.')
output containerAppsEnvironmentResourceName string = platform.outputs.containerAppsEnvironmentResourceName

@description('Log Analytics workspace resource ID.')
output logAnalyticsResourceId string = platform.outputs.logAnalyticsResourceId

@description('Log Analytics workspace resource name.')
output logAnalyticsResourceName string = platform.outputs.logAnalyticsResourceName

@description('Azure Container Registry login server used by the image build.')
output registryLoginServer string = platform.outputs.registryLoginServer

@description('Azure Container Registry resource name used by the image build.')
output registryName string = platform.outputs.registryName

@description('Showcase resource group name.')
output resourceGroupName string = showcaseResourceGroup.name

@description('Workload managed identity client ID.')
output workloadIdentityClientId string = platform.outputs.workloadIdentityClientId

@description('Workload managed identity resource name.')
output workloadIdentityResourceName string = platform.outputs.workloadIdentityResourceName
