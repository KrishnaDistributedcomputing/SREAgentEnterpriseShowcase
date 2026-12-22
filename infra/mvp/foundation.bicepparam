using './foundation.bicep'

param actionGroupShortName = 'sremvp'
param alertEmail = 'REPLACE_WITH_OWNER_EMAIL'
param applicationInsightsSamplingPercentage = 100
param budgetActualFinalThreshold = 100
param budgetActualFirstThreshold = 50
param budgetActualSecondThreshold = 75
param resourceGroupName = 'rg-sre-showcase-mvp'
param location = 'westus2'
param resourcePrefix = 'sre'
param environmentName = 'mvp'
param budgetAmount = 85
param budgetStartDate = '2026-10-01'
param budgetForecastThreshold = 90
param budgetContactEmails = [
  'REPLACE_WITH_OWNER_EMAIL'
]
param logRetentionDays = 30
param logAnalyticsSkuName = 'PerGB2018'
param registrySkuName = 'Basic'
param shouldCreateBudget = true
param shouldEnablePublicTelemetryIngestion = true
param shouldEnablePublicTelemetryQuery = true
param shouldEnableRegistryPublicNetworkAccess = true
param shouldEnableRegistryZoneRedundancy = false
param tags = {
  application: 'sre-agent-enterprise-showcase'
  costCenter: 'REPLACE_WITH_COST_CENTER'
  environment: 'mvp'
  expiresOn: '2026-10-31'
  managedBy: 'bicep'
  owner: 'REPLACE_WITH_OWNER'
}
