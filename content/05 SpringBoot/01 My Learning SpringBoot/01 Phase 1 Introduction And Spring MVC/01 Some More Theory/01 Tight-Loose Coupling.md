---
share: true
---

Tight Coupling
![[Pasted image 20251220150535.png|Pasted image 20251220150535.png]]
suppose made userService to send notification currently have smsNotificationservice . 
so make smsNotificationservice object in userService and use it .
but in future want emailnotification then have create another class make it as an object in userservice then implment all method for this also.
![[Pasted image 20251220151441.png|Pasted image 20251220151441.png]]
here Notification is smsnotifiaction service 
![[Pasted image 20251220151815.png|Pasted image 20251220151815.png]]
![[Pasted image 20251220152012.png|Pasted image 20251220152012.png]]

Loose Coupling
![[Pasted image 20251220151741.png|Pasted image 20251220151741.png]]
Instead of creating class of we make a notificationService interface and have email,sms implement it then we will use notification instance in Userservice .
We know that Notificationservice can be of email, sms instance as inherited;
so we create a Notificationservice instance as Email object and pass it in userservice 
![[Pasted image 20251220151418.png|Pasted image 20251220151418.png]]
![[Pasted image 20251220151625.png|Pasted image 20251220151625.png]]
![[Pasted image 20251220151555.png|Pasted image 20251220151555.png]]
![[Pasted image 20251220152020.png|Pasted image 20251220152020.png]]
