<html>
<body style="font-family: 'Inter', -apple-system, sans-serif; background-color: #f9fafb; margin: 0; padding: 40px 0;">
    <div style="max-width: 600px; margin: 0 auto; background-color: #ffffff; border-radius: 20px; border: 1px solid #e5e7eb; overflow: hidden; box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);">
        <!-- Header -->
        <div style="padding: 40px; background-color: #111827; text-align: center;">
            <div style="display: inline-block; background-color: #ffffff; padding: 12px; border-radius: 12px;">
                <span style="color: #111827; font-weight: bold; font-size: 24px; letter-spacing: -1px;">AI</span>
            </div>
            <h1 style="color: #ffffff; margin-top: 24px; font-size: 26px; font-weight: 800; letter-spacing: -0.5px;">Welcome to the Future of Work!</h1>
        </div>

        <!-- Body -->
        <div style="padding: 40px; color: #1f2937; line-height: 1.6;">
            <p style="font-size: 18px; font-weight: 600; margin-bottom: 16px;">Hello there,</p>
            
            <p style="font-size: 16px; margin-bottom: 24px;">
                We're thrilled to have you join our <strong>AI Agent Platform</strong>. You've been invited to collaborate and build intelligent workflows that redefine productivity.
            </p>

            <div style="background-color: #f3f4f6; border-radius: 12px; padding: 24px; margin-bottom: 32px; border-left: 4px solid #111827;">
                <p style="margin: 0; font-size: 15px; color: #4b5563;">
                    ${msg("executeActionsHtmlBody", "", linkExpiration, realmName, linkExpirationAttributes)}
                </p>
                <p style="margin: 8px 0 0 0; font-size: 15px; font-weight: 500;">
                    To get started, please click the button below to set up your account and verify your email.
                </p>
            </div>
            
            <div style="text-align: center; margin-bottom: 32px;">
                <a href="${link}" style="display: inline-block; background-color: #111827; color: #ffffff; padding: 18px 36px; border-radius: 12px; font-weight: 700; text-decoration: none; font-size: 16px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                    Complete Your Setup
                </a>
            </div>

            <p style="font-size: 14px; color: #6b7280; text-align: center;">
                This secure link will expire in <strong>${linkExpiration} minutes</strong> for your protection.
            </p>
        </div>

        <!-- Footer -->
        <div style="padding: 32px; background-color: #f9fafb; text-align: center; border-top: 1px solid #e5e7eb;">
            <p style="font-size: 13px; color: #9ca3af; margin: 0;">
                &copy; 2026 AI Agent Platform &bull; Intelligent Automation for Everyone
            </p>
        </div>
    </div>
</body>
</html>
