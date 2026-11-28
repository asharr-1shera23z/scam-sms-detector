# Labelling rules

| Label | Meaning | Typical examples |
| --- | --- | --- |
| scam | Clearly trying to steal money, a code or personal details | Fake BISP/Ehsaas payment · JazzCash/Easypaisa block "call 03XX" · fake bank KYC · fake job with registration fee · lottery/lucky draw · courier release fee · "sent money to your number by mistake" · "your son is in trouble, send money" · asks you to share an OTP |
| suspicious | Red flags, but not clearly a scam | Unknown short link with a gift · loan offer from unknown sender · "save my number and WhatsApp me" · survey with reward · pushy unverifiable promo |
| safe | Normal message, no harmful request | OTP that says do not share · real bank debit/credit alert · wallet receipt · Daraz/TCS delivery update · telecom bundle notice · family/friends chat · school/office notice |

## Tie-breakers
- Asks you to **share** a code/PIN/password -> scam. **Gives** a code and says don't share -> safe.
- Call/WhatsApp a **personal mobile (03XX)** to claim money or unblock an account -> scam. Official UAN (111-xxx-xxx) and asks nothing -> safe.
- Pay a **fee** to receive money, a prize, a job or a parcel -> scam.
- Unknown link + urgency/reward, no direct money request -> suspicious. Link + log in or pay -> scam.
- Informs you of something and asks for nothing -> safe.

## Scam families
Trained: BISP/Ehsaas prize · wallet block · bank KYC/card block · fake job fee · lottery/lucky draw · courier fee · wrong-number money · relative emergency · OTP theft.
**Held out (test only, group `scam_unseen`)**: fake PTA SIM block · fake FBR tax refund · crypto/investment group.

## Test set groups (100)
scam_seen 30 · scam_unseen 15 · suspicious 15 · safe_everyday 25 · safe_hard 15. Language ~40% Roman Urdu, 30% English, 30% mixed.

## Privacy
Mobile numbers become [PHONE], links [LINK], one-time codes [OTP] (`src/common.py:mask_numbers`). Invent all names. Never commit a real number, even a scammer's.
Limitation: with links masked, the model judges the wording around a link, not its domain.
