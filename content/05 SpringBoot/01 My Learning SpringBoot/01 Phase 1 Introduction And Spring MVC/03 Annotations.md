---
share: true
---

1. Controller : It is an annotation which allow us to map incoming api request to designated method used by Dispatcher Servlet of the Server .
2. RequestMapping : it have path( api address ) and method (like get ,put)
3. ResponseBody :  If want to send data back 
4. RestController : controller + ResponseBody
5. GetMapping : RequestMapping just method already define , used to send request from user to server
6. PostMapping : RequestMapping just method already define , used to send data from user to server
7. PathVariable :**Data is part of the URL path.**
```
/users/42 /orders/2024/items/7

@GetMapping("/users/{id}") 
public User getUser(@PathVariable int id) { 
return service.findById(id); }
```
8. RequestParam : **Data comes from the query string.**  
```
`/users?role=admin&page=2 /search?q=java&sort=desc`

`@GetMapping("/users") 
public List<User> getUsers(     @RequestParam String role,     @RequestParam(defaultValue = "0") int page )
 {     return service.findUsers(role, page); }`
```
9. Mixed of above code :  PathVariable and RequestParam
```
`@GetMapping("/users/{id}/orders")
 public List<Order> getOrders(     @PathVariable int id,     @RequestParam(required = false) String status ) 
 {     return service.getOrders(id, status); }`

URL:
`/users/10/orders?status=DELIVERED`
```
10. Request Body : When want to mapped user send json body used .

