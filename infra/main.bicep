@description('Location for all resources')
param location string = resourceGroup().location

@description('Container App name')
param appName string = 'agentic-azure-mi'

@description('Container image (e.g., ghcr.io/org/repo:tag or acr.azurecr.io/repo:tag)')
param containerImage string

var logName = '${appName}-law'

resource law 'Microsoft.OperationalInsights/workspaces@2022-10-01' = {
  name: logName
  location: location
  properties: {
    retentionInDays: 30
    features: {
      searchVersion: 1
    }
  }
}

resource env 'Microsoft.App/managedEnvironments@2023-05-01' = {
  name: '${appName}-env'
  location: location
  properties: {
    appLogsConfiguration: {
      destination: 'log-analytics'
      logAnalyticsConfiguration: {
        customerId: law.properties.customerId
        sharedKey: law.listKeys().primarySharedKey
      }
    }
  }
}

resource app 'Microsoft.App/containerApps@2023-05-01' = {
  name: appName
  location: location
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    environmentId: env.id
    configuration: {
      ingress: {
        external: true
        targetPort: 8080
      }
      registries: []
      secrets: []
    }
    template: {
      containers: [
        {
          name: 'api'
          image: containerImage
          env: [
            { name: 'PORT', value: '8080' }
            // Add your OpenAI/Azure OpenAI vars via revision update or secrets
          ]
          resources: {
            cpu: 1.0
            memory: '2Gi'
          }
        }
      ]
    }
  }
}

output containerAppUri string = 'https://' + app.properties.configuration.ingress.fqdn
output principalId string = app.identity.principalId
