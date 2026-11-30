# Free Tier Threshold & Risk Flagging Logic

## 1. Risk Classification Rules
Each tracked AWS service is evaluated daily against its monthly Free Tier quota using the formula:
`Utilization (%) = (Current Usage / Monthly Free Tier Limit) * 100`

| Risk Status | Threshold | Action / Meaning |
| :--- | :--- | :--- |
| **SAFE** | `< 50%` | Normal consumption within free tier allowance. |
| **WARNING** | `50% – 79.9%` | Moderate usage; monitor weekly trend. |
| **AT_RISK** | `80% – 99.9%` | High risk of exceeding free tier before month-end; review running instances/storage. |
| **BREACHED** | `>= 100%` | Free tier limit exceeded; pay-as-you-go billing has started. |

## 2. Tracked Free Tier Baselines
- **Amazon EC2:** 750 hours/month (t2.micro / t3.micro)
- **Amazon S3:** 5 GB Standard Storage
- **AWS Lambda:** 1,000,000 requests/month
- **Amazon RDS:** 750 hours/month (Single-AZ db.t3.micro / db.t4g.micro)
