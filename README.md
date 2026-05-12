# سامانه Reset Password کاربران Wallix Bastion

## با استفاده از این سامانه میتونید دسترسی Change Password به  کاربر سامانه Wallix Bastion رو بدید.

همانطور که میدونید سطوح دسترسی در نرم افزار Wallix Bastion صرفا بر اساس منو هست! و این یک ضعف بزرگ به شمار میاد. حالا این موضوع یعنی چی؟ یعنی یک کاربر یا به منو مربوط به کاربران (یا هر منو دیگری) دسترسی دارد یا ندارد. اگر دسترسی داشته باشد به تمام مولفه های یک موجودیت کاربر شامل نام، و نام نمایشی و ایمیل و usergroup ها (دسترسی) ها و .... دسترسی خواهد داشت.
با توجه به احساس نیاز به این ویژگی که یک کاربر بتواند فقط رمز عبور کاربران تحت مدیریت خودش رو ریست کنه و کاربر رو Unlock کنه (موضوعی که مربوط به Reset Password به خساب میاد) این سامانه توسعه یافت.
ویزگی های دیگه ای هم داره که با توجه به نیاز یکی از سازمان ها توسعه داده شد و با اجازه خودشون بعد اصلاحاتی، روی گیت هاب قرار میگیره:
- امکان تغییر Display Name
- امکان Reset Password
- امکان Unlock کردن کاربر (این ویژگی در API وجود نداشت و فقط از طریق پورتال خود سامانه در دسترس بود. که با تکنیک هایی، پیاده سازی شد. برای توسعه به فایل log تولید شده بعد از دیپلوی برنامه دقت کنید! با این ویژگی میتونید هر امکانی که توی API نیست پیاده سازی کنید😉) 
- مشاهده آخرین تاریخ اتصال کاربر (میلادی و شمسی)
- مشاهده تاریخ انقضای کاربر اگر کمتر از 3 روز باقی مانده باشد (ساعت شنی کنار username. ⌛هر چه قدر کمرنگ تر باشد، به انقضا نزدیک تر است!)
تم تاریک و روشن! 🌙


امکان دریافت پالیسی پسورد به صورت خودکار، تولید خودکار پسورد طبق پالیسی، و صحت سنجی پسورد وارد شده توسط کاربر پیش از اعمال از جمله امکانات این سامانه هست.
لازم به ذکر هست سازمان مدنظر داشت که پالیسی خاصی برای Display Name ها رعایت بشه، سپس امکان Reset Password فراهم بشه که براشون انجام شد. 

امکان دیگه ای که هست اینه که میتونید در قسمت Default Password، یک رمز عبور انتخاب کنید (یا به صورت خودکار تولید کنید) و سپس از این رمز عبور، برای تعدادی کاربر، استفاده کنید، بدون اینکه نیاز باشه، هر بار دستی تکرارش کنید!

باکس سرچ در هر دو ستون Username و Display جست و جو میکنه. دکمه آبی رنگ کناز، اطلاعات رو به روز میکنه
ردیف های تار، Disabled هستند
ردیف های Lock (قرمز) کاربر رمزعبور رو اشتباه وارد کرده و Lock شده
ردیفی که status زرد هست، کاربر منقضی شده (ساعت نمایش داده نمیشود، فقط زمانی ساعت رویت خواهد شد که 3 روز یا کمتر به انقضا باقی مانده)


این سامانه به صورت پروکسی پیاده سازی شده تا از ارتباط مستقیم کلاینت با PAM برقرار نباشه و از یک مسیر امن (فایل سرور با فرمت .py)، با PAM ارتباط گرفته بشه
به همین دلیل برای نصب باید پایتون رو روی سیستمی که میخواد به عنوان سرور عمل کنه، نصب کنید! فایل نصب آفلاین پایتون در دسترس هست و میتونید از همون استفاده کنید


###  نکات مربوط به Wallix Bastion هنگام بهره برداری از WAB user reset password
اگر میخواهید کاربر بهره بردار، به تعدادی محدودی کاربر برای reset password دسترسی داشته باشه، باید یک گروه درست کنید، کاربران مد نظر رو داخل اضافه کنید. سپس از قسمت پروفایل ها یک پروفایل ایجاد کنید و این پروفایل رو محدود کنید به usergroup که ایجاد کردید (User group limitations) و کاربران هدف رو داخل قرار دادید. در قسمت GUI features یا rights مولفه Users روی Modify قرار بدید (سامانه فقط امکان تغییر رمز عبور و display name رو به کاربر بهره بردار خواهد داد، حتی اگر بخواد API غیر از این دو مورد بزنه، مسدود میشه). مولفه settings هم باید روی view باشه (برای دریافت پالیسی پسورد!)




# Wallix Bastion User Reset Password System

## Using this system, you can grant Change Password access to Wallix Bastion system users.

As you know, access levels in Wallix Bastion software are based solely on menus! This is considered a major weakness. Now, what does this mean? It means a user either has access to the users menu (or any other menu) or not. If they have access, they will have access to all components of a user entity including name, display name, email, usergroups, permissions, etc.

Due to the need for a feature where a user can only reset the password of users under their management and unlock the user (an issue related to Reset Password functionality), this system was developed.

There are other features that were developed according to the needs of one organization and, with their permission, after modifications, are being placed on GitHub:
- Ability to change Display Name
- Ability to Reset Password
- Ability to Unlock user (this feature was not available in the API and was only accessible through the system's portal. It has been implemented using certain techniques. Pay attention to the log file generated after deploying the program for development! With this feature, you can implement any functionality not available in the API 😉)
- View user's last connection date (Gregorian and Solar Hijri)
- View user's expiration date if less than 3 days remaining (hourglass next to username. ⌛ The more faded it is, the closer to expiration!)
- Dark and light theme! 🌙

The ability to automatically retrieve password policy, automatically generate passwords according to the policy, and validate user-entered passwords before applying are among this system's features.

It is worth mentioning that the organization in question wanted a specific policy to be followed for Display Names, after which Reset Password would be enabled, and this was done for them.

Another feature is that in the Default Password section, you can choose a password (or automatically generate one) and then use that password for multiple users without needing to manually repeat it each time!

The search box searches in both Username and Display columns. The blue button next to it refreshes the information.
Dimmed rows are Disabled.
Locked rows (red) indicate the user entered the wrong password and is locked.
Rows with yellow status indicate the user has expired (the hourglass is not displayed; it will only be visible when 3 days or less remain until expiration)

This system is implemented as a proxy to avoid direct client-PAM communication and to communicate with PAM through a secure path (file server with .py format). Therefore, for installation, you need to install Python on the system that will act as a server! The offline Python installation file is available, and you can use that.

## Notes regarding Wallix Bastion when using WAB user reset password

If you want an operator user to have access to reset passwords for only a limited set of users, you should create a group, add the desired users to it. Then create a profile from the profiles section and limit this profile to the usergroup you created (User group limitations) and place the target users inside it. In the GUI features or rights section, set the Users component to Modify (the system will only allow the operator user to change the password and display name; even if they try to call the API for anything other than these two, it will be blocked). The settings component should be set to View (to retrieve the password policy!)
