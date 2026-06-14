
going to start research 

fast api is a framwork tp make api( used by softwares to communicate ). it uses something called uvicorn as a server . so i dont need to make my own server . im the client and its the server . but i had understand proper inner working . also when u rn a basic get , post etc . some kind of ui opens . so what i understand is this is a way to test our api and its just a set of codes and not a full program . 


state 
it is the data, condition , stored information of a program at a certain point of time that affects how it behaves 

backend needs state to persist data , store user interaction, maintain data consistency etc 
backends are stateful as they are not a constant . the functionality would vary based on past states . 


in memeory data is stored in ram whle the program is running . its lost when program s closed 
 
if something is stpred and commited in a data base or some other wsay which allows data to persist even after the appliction closes is called a persistemt data base 

it remains after app restarts and dies 

now i need to understamt what happens when a user sign up  but that leads me to  the following (

    The Internet is the global, physical infrastructure of interconnected networks, servers, and devices, while the World Wide Web (WWW) is an information-sharing system that runs on top of the internet using HTTP to access linked documents via browsers


    client and server connect using 3 way hand shake .sync , sync-ack , and ack . i assume its like bt of data that they use to determine the connection probably with some kind of authetication as well . cuz not all cliemts can access one server ad connect 

    one way functions are which where getting outut from input is easy but reverse engineering output to get the inpt is infeasible . 

    i font understad why its imposibble tho . isnt there some inverse function ?


    i dont know exactly the mathematics of hasing . thas all i know that its a one way function used to hash a passowrd and there are many functions in the maret that devs use 


    but from what i know its not possible  to the password but really hard 



    passwords are hashed as incase of data breach the hacker do nit get the exact password 


    im sure there is some tool way we can decrypt an hash 


    onky password is hashed and thngs like uid , username , sat etc are plain text 

)

based on this what i think hapen is when a user sign ups . its uid is created . and username is stored . a password is hased frst . maybe with salt ( just some random word i think is used to make the hash value more compex )

and then that is stored along with other info 


once everything is done wothout issue . the user is SIGNED up ( added to database )

IKNW HOW HASHING AND ECRYPTIO ARE DIFFERENT 

HASHING IS ONE WAY 
ENCYTION CAN BE DECRY[TIED 
IT USES KEYS FOR THAT UNLINKE HASHING 

THOUGH I DID NOT UNDERSTAND PROPER WORKING OR ENCRYPTION ( SHOULD I RESEARCH IT NOW ?) ]


but i still dont get why -(The backend never “remembers” a user — it reconstructs identity from data every time.)
it just reconstructs the passowrd from what i learnt 

now coming onto token -
a token is a a long strong like a badge that indicates a user has successfully logged in 
using it the user does not have to login in again and again as http is stateless

while loking into jwt i got to know its just anither token with differnt functionality but i dd nt understand this paragraph -(
    Why is it Signed, not Encrypted?
Signed: Means "I can see the data, but I can prove it hasn't been changed." It's like a letter with a wax seal. You can read the letter, but if the seal is broken, you know it's fake.
Encrypted: Means "I cannot see the data at all."
Why sign it? The server just needs to know who you are. Hiding the user_id isn't usually necessary, but proving that the user didn't change their user_id from 55 to 1 (Admin) is vital.
Why the server doesn't need to store it:
This is the magic of JWTs. Because the Signature can only be recreated by someone who knows the Secret Key, the server doesn't need a list of "active tokens."
When a JWT arrives, the server mathematically recalculates the signature.
If the math checks out, the server trusts the payload data without looking at a database. This makes the server "Stateless
)
 whats woth this sateless stuff .i though server was statefull as our database is stateful .  i dont get it . and the signatire and signing stuff went above my head . i dont get jwt 



from my further research i think 

an http connectionin is done after one message and thats why the server will forget what happened and so the server is stateless 

also abut the ownwer shpi stuff in a database . that hapends via verifing the userid

and orm is just an an abstracted way to write sql ( easy to write )but less control 


full lifecycle is that - 
user signs up 
via the hashing mechanism . uid and other details created 
now when the user logs in .(middleware comes in ) what happens is authentication - checking weather has matches or not . if yes then token is created . but since after this request the connection will be done . the server signs it ( a key that he identifies so i wont have to login again and again everytine i try to use that backend . IN OUR CASE A JWT IS MADED )also WHEN I I GO TO THAT WEBSITE AGAIN MY JWT IS FIRST CHECKED AND THEN  signature is checked , its expiry and vaidity AFTER THAT MY ROLE IS CHECKED THAT IS THE AUTHORIZATION PART HAPPENS THEN WE ENDER BSSINESS LOGOC . 


QUESTIONS I HAD WHILE RESEARCHING - 
-does http work only with json 
-why am i seeing json everywhere \
-is authentication using fastapi and a server similar to me logging in a website ?

 -http , tcp , www , internet , ip , browsers , websites , normal web , packets dark web . im confused in seeing the bigger picture what and how they exactly are and how they are interconnected and different from each other and how were they built  .also are some of them a software /line of codes ?  i know the basic definition of all of these terms but fail to truly conect them 


UKNOWNS-
Pydantic
Dajango 
Uvicorn server 
Decorator 
Endpoints 
Curl
Requests liabrary 
HttpExeption 
base model
Asyncpg 
layers in tcp 
theory of tcp 
and full networking theory 
curl 
sql injection
jwt
AES
public and private key 
encryption theory 
inspect tools and its use cases for me 
actual math of hashing ?

NOW MY MAIN ISSUE- 
i saw basic operations on fast api while i was researchng and i got them .but i still dont understand how will i get authentication here ,will any ui be used in this ? do i need emails , there is nt website involved or do would we do it by the default path . i cant see how i make a program that i sign up , then log in . 

what i think im gonna do - set up fast api . connect it to a data base. i already know how to create a data base in postgressql . 

but before that connection we need to add all the auth features . what ill think ill do is use prints and terminal . first i will ask for signup or login in . if sign up then the password hashing stuff , token creation etc while also creating a connection with data base. now i dont know when to keep connection and remove it . now i go bac to login . do authentication .all the things i mentioned and i come to bussiness logcic where al the crud functions will be . now i dont know what are the crud functions for this project . amd what will i see .will everything happen through terminal . or will that thing callwed swagger ui come in play . i got to know much but am confused .

THS CONCULDES MY FORST RESEARCH SESSION FOR THIS PROJECT 

ok so 
pydantic , query parameter, request 


password should be converted to bytes 

base 64 
(loginemail,) tuple stuff


why -token: str = Depends(oauth2_scheme


ok so order of error catching matters 
u need to understamd whoch class catches which error and whch is the parant class



lets say we removed the exeption hadling during insert and rollback 
the db would remaon same but the connection will become unsabel 
so incase of connection pool my transation will not be case becuase there was no rollback to reset the connection 
transation are atomic


u have to make the hash paswswroed table as bytea , not a stringt 
bytea is a array of bytes 

u need to initialze conn and curr as none cuz if some conection break the system survives 

xq


when i get the hashed passprd tp check in login . the db returns a memory view as big binary data into bytes every time is expensive


“ is a smart quote (Unicode)

JSON ONLY accepts ASCII double quotes: "



pyscop is sync so dont do it in async endpoint 




ok after redis 

mistakes i made 

not applying ownership in the redis 
i accidently create one common cache instead of unique for all users 

cache should happen in /me instead of loggin 

couter should also be unique to a email 
i made a global counter by mistake

r.close was not reatching as i wrote it after return 

in login count incremet i was incrementing only when a password succeds so filed attempts were not counting 



verify request should be post not get 

counter should incriment only when user does something wrng not when server fails 

token must be reset after request 

when raising exeptions the raise shoukd be outside if conn otherwise exeptions xcould be skipped and api might lie to us 