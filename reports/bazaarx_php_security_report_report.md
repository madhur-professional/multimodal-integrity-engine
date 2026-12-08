# Integrity Report: bazaarx_php_security_report.pdf

- **Total Integrity Risk:** HIGH
- **Peer Similarity:** 45.4%
- **External Similarity:** 0.0%
- **AI-Generated Probability:** 20.0%
- **Summary:** 4 peer match(es) and 0 multimodal match(es) detected (max similarity 0.94).

## Peer Matches (4)
### Match 1: `bazaarx_php_security_audit_report.docx` (94.1%)
- **Location:** query_page: 1
- **Query Passage:** > bazaarx php website ( bazaarx. co / core ) — security audit report executive summary a comprehensive source - code security audit of the bazaarx php / laravel application revealed multiple critical and high - severity vulnerabilities that expose the platform to full database destruction, universal account takeover ( including admin accounts ), free order / payment bypass, unauthorized wallet / razorpayx payouts, sql injection, and arbitrary file upload. severity count key risks identified critical 6 unauthenticated db : wipe route, password reset without otp check, sociallogin without oauth verification, disabled auth : api middleware group
- **Matched Passage:** > a comprehensive source - code security audit of the bazaarx php / laravel application revealed multiple critical and high - severity vulnerabilities that expose the platform to full database destruction, universal account takeover ( including admin accounts ), free order / payment bypass, unauthorized wallet / razorpayx payouts, sql injection, and arbitrary file upload.

### Match 2: `bazaarx_php_security_audit_report.docx` (87.3%)
- **Location:** query_page: 3
- **Query Passage:** > $ properties - > orderbyraw ( " json _ unquote ( json _ extract ( payload, ' $. \ " { $ request - > get ( ' asc ' ) } \ " ' ) ) asc " ) ; ● impact : user - controlled asc / desc query parameters are interpolated directly into raw sql, allowing sql injection. ● remediation : whitelist allowed json field names ( e. g., in _ array ( $ field, [ ' ask _ in _ cr ', ' area _ in _ sqft ', ' rate _ in _ sqft
- **Matched Passage:** > $ properties - > orderbyraw ( " json _ unquote ( json _ extract ( payload, ' $. \ " { $ request - > get ( ' asc ' ) } \ " ' ) ) asc " ) ;

### Match 3: `bazaarx_php_security_audit_report.docx` (83.7%)
- **Location:** query_page: 1
- **Query Passage:** > bazaarx php website ( bazaarx. co / core ) — security audit report executive summary a comprehensive source - code security audit of the bazaarx php / laravel application revealed multiple critical and high - severity vulnerabilities that expose the platform to full database destruction, universal account takeover ( including admin accounts ), free order / payment bypass, unauthorized wallet / razorpayx payouts, sql injection, and arbitrary file upload. severity count key risks identified critical 6 unauthenticated db : wipe route, password reset without otp check, sociallogin without oauth verification, disabled auth : api middleware group
- **Matched Passage:** > bazaarx php website ( bazaarx. co / core ) — security audit report

### Match 4: `bazaarx_php_security_audit_report.docx` (71.3%)
- **Location:** query_page: 3
- **Query Passage:** > $ properties - > orderbyraw ( " json _ unquote ( json _ extract ( payload, ' $. \ " { $ request - > get ( ' asc ' ) } \ " ' ) ) asc " ) ; ● impact : user - controlled asc / desc query parameters are interpolated directly into raw sql, allowing sql injection. ● remediation : whitelist allowed json field names ( e. g., in _ array ( $ field, [ ' ask _ in _ cr ', ' area _ in _ sqft ', ' rate _ in _ sqft
- **Matched Passage:** > remediation : whitelist allowed json field names ( e. g., in _ array ( $ field, [ ' ask _ in _ cr ', ' area _ in _ sqft ', ' rate _ in _ sqft ' ], true ) ) before passing to orderbyraw.


## Multimodal Matches (0)
None.

## External Reference Matches (0)
None.
