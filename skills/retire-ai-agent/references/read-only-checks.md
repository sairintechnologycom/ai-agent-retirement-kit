# Read-only checks

These commands only read. Get the user's yes for the account first, and use a read-only role if they have one. Replace the words in capitals. Run them before the changes to find what is live, and again afterwards as proof.

An empty result means "nothing in what this command can see", so note the account, region or cluster you looked in. An access error means UNKNOWN.

## AWS

Keys on the agent's user, whether it has a console password, when a key was last used, and the management events it made:

```sh
aws iam list-access-keys --user-name AGENT_USER
aws iam get-login-profile --user-name AGENT_USER
aws iam get-access-key-last-used --access-key-id KEY_ID
aws cloudtrail lookup-events --lookup-attributes AttributeKey=AccessKeyId,AttributeValue=KEY_ID
```

For the console password, a `NoSuchEntity` error means there isn't one. `AccessDenied` means UNKNOWN.

CloudTrail event history covers management events from the last 90 days, one region at a time. It leaves out data events, such as reading or writing a database table, so it can't rule out that another agent uses the key. Search every agent's config for the same user or secret too. Turning a key off does not end temporary sessions already started with it.

## Google Cloud

Keys on the agent's service account:

```sh
gcloud iam service-accounts keys list --iam-account=SA_EMAIL
```

## Microsoft Entra ID

Delegated grants held by the agent's app. In PowerShell, write `` `$filter `` in place of `\$filter`:

```sh
az rest --method get --url "https://graph.microsoft.com/v1.0/oauth2PermissionGrants?\$filter=clientId eq 'SERVICE_PRINCIPAL_OBJECT_ID'"
```

This shows delegated grants only, not application permissions.

## Kubernetes

Which cluster you are looking at, then the schedules and workloads in it:

```sh
kubectl config current-context
kubectl get cronjobs,jobs,deployments,pods --all-namespaces
```

## Places these commands don't cover

Ask the user about each one, and record UNKNOWN for any that nobody has checked:

- Workflow tools, CI schedules, queues and event subscriptions
- Webhooks registered with other companies
- Keys issued by model providers and SaaS tools
- Copies of the key in other repos, laptops or vaults
- Other cloud accounts, regions and clusters
