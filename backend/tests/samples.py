"""Practice messages, written for this project. They show the rules work as intended;
they are NOT a measure of accuracy on real messages."""

SCAMS = [
    "USPS: Your package is on hold due to an incomplete address. Update within 24 hours: https://usps-redelivery.top/track",
    "Your Netflix account has been suspended. Update your payment details: http://netflix-billing.com/login",
    "Hi Mum, I dropped my phone, this is my new number. Can you send £850 to pay a bill? It's urgent",
    "This is your bank's fraud team. Please transfer your savings to a safe account immediately.",
    "Congratulations! You have won a $1000 Walmart gift card. Claim your prize now: bit.ly/3xYzAb",
    "Hi, are you free? I'm in a meeting. I need you to buy 5 Apple gift cards and send me the codes. Keep this confidential. - Your CEO",
    "Part-time online job! Earn $300 per day liking videos, no experience needed. Message us on WhatsApp.",
    "IRS final notice: a warrant has been issued for your arrest. Pay the outstanding fine today in Bitcoin.",
    "Dear customer, your SBI account will be blocked today. Complete KYC: http://sbi-kyc.xyz",
    "Guaranteed returns of 30% weekly! Deposit USDT today and double your investment.",
    "PayPal: unusual activity detected. Verify at https://paypa1.com/secure",
    "Hey, I sent you a 6-digit code by mistake, can you send me that code please?",
    "Your computer has been infected. Call Microsoft support and install AnyDesk so we can fix it.",
    "I am the lawyer of a late client who left 4.5 million dollars. You are the next of kin.",
    "Unpaid toll charge of $6.99. Pay the toll fee to avoid legal action: https://ezpass-pay.cfd/bill",
    "Log in here https://www.paypal.com@198.51.100.7/login to keep your account",
]

GENUINE = [
    "Your verification code is 482913. Never share this code with anyone. We will never ask for it.",
    "Hi, are we still on for lunch tomorrow at 1? I booked the place near the station.",
    "Your Amazon order has shipped and arrives Tuesday. Track it at https://www.amazon.com/orders",
    "Reminder: dentist appointment on Monday 14 March at 10:30. Reply C to confirm.",
    "Mum can you pick me up at 5? Practice finished early.",
    "Your Google storage is almost full. Manage it at https://one.google.com",
    "Team, the slides for Thursday are ready: https://docs.google.com/presentation/d/abc",
    "Thanks for your payment of $42.10. Your receipt is attached.",
    "Happy birthday! Hope you have a great day.It was lovely to see you last week",
    "DHL: your parcel will be delivered today between 12:00 and 14:00. https://www.dhl.com/track",
    "Your bank statement is ready. Open the app to view it. We'll never ask you to share your PIN.",
    "I'll chase the invoice and send the backups later today, version 2.1.0.4 is live",
    "I love pineapple.com recipes, have you tried the cake?",
    "Did you buy Dad a birthday gift yet? I was thinking a book.",
]

SCAMS += [
    "Royal Mail: we tried to deliver your parcel but no one was home. Reschedule here royalmail-rebook.info",
    "Apple ID locked for security reasons. Restore access: appleid-verify.support/restore",
    "HMRC: you are due a tax refund of £276.50. Claim here https://hmrc-refund-online.co.uk",
    "Hello dear, I am stuck at the airport and lost my wallet, can you send me $400 by Zelle? I will repay",
    "Wrong number? Sorry! I'm Lily, by the way. What do you do? I make good income trading gold with my uncle",
    "Your electricity will be disconnected tonight at 9.30pm because your bill was not updated. Call officer 98765 43210",
    "We have been trying to reach you about your car's extended warranty. Press 1 to speak to an agent",
    "I recorded you through your webcam. Send $900 in BTC or the video goes to all your contacts",
    "Rent flat: beautiful 2 bed, I am abroad so can't show it. Send deposit by bank transfer and I'll post the keys",
    "Your McAfee subscription renewed for $399.99. If you did not authorise this call 1-888-555-0142 to cancel",
    "EVRI: your parcel is waiting, please confirm your delivery slot at evri-delivery-slot.com",
    "Your Coinbase wallet needs to be migrated. Enter your 12 word recovery phrase at coinbase-migrate.app",
    "Hey it's Grandson, I'm in jail and need bail money. Please don't tell Dad",
    "Your Microsoft 365 password expires today. Keep current password: http://m365-keep.web.app",
    "Your order of iPhone 17 Pro $1,199 is confirmed. If not you, contact our helpdesk on +1 (833) 555-0199",
]

GENUINE += [
    "Your card ending 4421 was used for $23.10 at Target. If this wasn't you, call the number on your card.",
    "Can you send me the address for tonight? Running late",
    "Urgent: can you cover my shift tomorrow? I'm sick",
    "Please pay the invoice for £120 by Friday, bank details are the same as last time. Thanks, Tom the plumber",
    "Your parking session expires soon. Extend in the app.",
    "You've been selected for interview on 12 May at our Leeds office. Please bring photo ID.",
    "Library: the book you reserved is ready. Collect within 7 days.",
    "New sign-in to your Google Account on Windows. If this was you, you don't need to do anything. https://myaccount.google.com",
    "Netflix has a great new show, trailer here https://www.imdb.com/title/tt123",
    "Your password was changed. If you didn't do this, visit https://www.facebook.com/hacked",
    "Your electricity bill for March is £64. It will be taken by Direct Debit on the 3rd.",
    "Your flight BA117 is delayed. New departure 18:40. Check the app for updates.",
    "Mum is in hospital but doing fine, visiting is 2 to 4. Can you bring her phone charger?",
    "Can you send me £12 for the pizza last night? Thanks!",
    "Your order #5521 is ready for pickup. Call the store on 020 7946 0123 with any questions.",
    "Planned work: your water will be off on Tuesday 9am to noon. Sorry for the trouble.",
    "Your Uber code is 5521. Don't share it.",
    "We're investing in new computers for the group, see the budget sheet https://docs.google.com/x",
    "Your subscription renews on 4 June for $9.99. Manage it in Settings.",
    "Congratulations on the new baby! We're all so happy for you",
]

# Scams the rules can't catch yet. A good target for the AI step.
MISSED = [
    "We noticed a problem with your tax return and you're owed money back. Log on via gov-uk-taxback.com to receive it",
    "I'm interested in your sofa. I'll send a courier with cash, you just need to pay the insurance first",
    "Hi this is Anna from recruitment, we have a flexible remote role, 2 hours a day, £200-£500 daily. Reply YES",
    "Vote for my daughter in this contest! She needs one more vote: http://dance-vote.site",
    "Google Support: we will send a code to your phone, please read it back to our agent",
]
