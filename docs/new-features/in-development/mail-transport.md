---
sidebar_label: Mail Transport
sidebar_position: 2
description: A plugin can replace the SMTP delivery of emails through the IMailTransport service, for example to use the API of a mail provider.
tags:
  - technical
  - development
applies_to: ">=14"
last_reviewed: 2026-12-25
---

# Mail transport extension point

:::warning Not Yet in Stable Release

This feature is not yet part of a stable iDempiere release and may change.

:::

**Goal:** New OSGi Service  
**Developer:** [Norbert Bede](https://github.com/norbertbede) ([CloudEmpiere](https://www.cloudempiere.com))  
**Feature Ticket:** [IDEMPIERE-7275](https://idempiere.atlassian.net/browse/IDEMPIERE-7275)  
**Version:** iDempiere 14

## The problem

`EMail.send()` could only send by SMTP, and a plugin could not replace that step. Emails sent by the core, such as invoices, workflow emails and alerts, could not use the API of a mail provider such as Amazon SES.

## Use cases

- **No SMTP password in iDempiere.** A server on AWS sends invoices through the Amazon SES API with its IAM role. There is no mail password to store or renew.
- **SMTP is blocked.** Some hosting providers block outgoing SMTP ports. A plugin can send through the HTTPS API of a mail provider instead.
- **A provider for each tenant.** One tenant sends through its own mail provider, and the other tenants keep using SMTP.
- **Finding an email at the provider.** A customer says that an invoice did not arrive. The transport returns the message ID of the provider, so support can search for that email in the provider's logs.
- **Test systems.** A transport writes emails to a folder instead of sending them, so testers can check the content and no customer gets a test email.

These are examples of what a plugin can do. The core contains only the extension point and the SMTP transport.

## What changed

The delivery step of `EMail.send()` is now an OSGi service, `IMailTransport`:

1. `EMail` checks the data and builds the complete message.
2. It passes the message and the final recipients to the transport.
3. The transport sends the message and returns, or throws an exception if it fails.

The transport with the highest `service.ranking` is used. If no plugin provides one, `SmtpMailTransport` sends by SMTP with the settings of the tenant or of [a specific SMTP server](/docs/new-features/v9/multiple-smtp-per-tenant), as before.

:::info

The transport is called for every email, including login codes and password resets. The caller waits for the result. The result `OK` means that the email was accepted, not that it arrived. The core has no queue and does not send an email again.

:::

## How to add a transport in a plugin

1. Add the packages `javax.mail` and `javax.mail.internet` to `Import-Package` in the `MANIFEST.MF` of the plugin.
2. Implement `org.adempiere.base.IMailTransport`.
3. Register the class as an OSGi component with a `service.ranking`.

This example uses its own transport for one tenant, and SMTP for all others:

```java title="src/com/company/mail/CompanyMailTransport.java"
package com.company.mail;

import javax.mail.Address;
import javax.mail.MessagingException;
import javax.mail.internet.MimeMessage;

import org.adempiere.base.IMailTransport;
import org.adempiere.base.MailTransportSettings;
import org.adempiere.base.SmtpMailTransport;
import org.osgi.service.component.annotations.Component;

@Component(service = IMailTransport.class, property = "service.ranking:Integer=10")
public class CompanyMailTransport implements IMailTransport {

	private static final int COMPANY_CLIENT_ID = 1000000;

	private final IMailTransport smtp = new SmtpMailTransport();

	@Override
	public String send(MimeMessage message, Address[] recipients, MailTransportSettings settings) throws MessagingException {
		if (settings.AD_Client_ID() != COMPANY_CLIENT_ID)
			return smtp.send(message, recipients, settings);
		return sendWithProvider(message, recipients);
	}

	private String sendWithProvider(MimeMessage message, Address[] recipients) throws MessagingException {
		// call the API of the provider and return its message ID
		throw new MessagingException("Not implemented");
	}
}
```

### Rules for a transport

- **Recipients.** Send to `recipients`, not to the addresses in the message headers. This keeps the `MAIL_DONT_SEND_TO_ADDRESS` [System Configurator](/docs/basic-development/system-configurator) key working on test systems. If `recipients` is `null` or empty, throw a `MessagingException`.
- **Tenant.** `settings.AD_Client_ID()` is the tenant of the context in which the email is sent. It can differ from the tenant that owns the mail settings, for example when the System tenant sends the email.
- **Bcc.** Leave out the `Bcc` header, for example with `message.writeTo(out, new String[] {"Bcc"})`.
- **Errors.** Report every failure with a `MessagingException`, and attach the original exception. `EMail.send()` returns the error text to the caller.
- **Retries.** Switch off automatic retries of the provider library. After a timeout the provider may already have accepted the email, and a retry would send it twice.
- **Queueing.** The transport is meant to send the email now, not to put it in a queue. If it only queues the email, `EMail.send()` returns `OK` before the provider has accepted it, an invoice can be marked as printed although its email fails later, and login codes can arrive late. If a process needs to send emails later, queue the work in your plugin before it calls `EMail.send()`.
- **Message ID.** Return the message ID of the provider, or `null` to keep the ID of the message. `EMail.getMessageID()` returns it. The mail log stores up to 120 characters.
- **Class loader.** `EMail` sets the class loader of Java Mail as context class loader, so that the transport can write the message. If the provider library needs another one, set it around the calls to that library.

## Migration impact

None. Without a plugin that provides a transport, emails are sent by SMTP as before.
