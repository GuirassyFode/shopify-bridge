# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial public release
- Shopify GraphQL API integration for order redemption
- Redis-based idempotency for duplicate prevention
- Comprehensive input validation and error handling
- Modern responsive UI with real-time validation
- Docker and docker-compose support
- GitHub Actions CI/CD pipeline
- Detailed logging for audit trails

### Fixed
- Removed invalid `financialStatus` field from GraphQL query

### Security
- CSRF protection on all POST endpoints
- Input sanitization and validation
- XSS prevention via Jinja2 auto-escaping
- Secure session management with SECRET_KEY

## [0.1.0] - 2025-12-06

### Added
- Beta release with core functionality
- Voucher redemption against Shopify orders
- Test order creation script
- Environment configuration support
- Basic error handling

---

## [Future Releases]

### Planned for v0.2.0
- [ ] Rate limiting per user/IP
- [ ] Webhook support for order updates
- [ ] Admin dashboard for redemption statistics
- [ ] Support for tiered/batch vouchers
- [ ] Email notifications
- [ ] Bulk voucher import
- [ ] Analytics and reporting

### Planned for v1.0.0
- [ ] Production hardening
- [ ] Multi-tenant support
- [ ] Advanced access control (RBAC)
- [ ] Audit logging to external services
- [ ] Payment gateway integration
- [ ] Mobile app support

---

## How to Update This Changelog

Add entries to the [Unreleased] section during development.
When releasing a new version:
1. Rename [Unreleased] to [X.Y.Z] with date
2. Add link at bottom: `[X.Y.Z]: https://github.com/yourusername/shopify-bridge/releases/tag/vX.Y.Z`
3. Create new [Unreleased] section
