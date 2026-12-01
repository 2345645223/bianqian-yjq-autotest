package com.system.controller;

import com.google.code.kaptcha.impl.DefaultKaptcha;
import com.system.common.Result;
import com.system.entity.User;
import com.system.service.UserService;
import com.system.util.FileUtil;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import javax.imageio.ImageIO;
import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpServletResponse;
import javax.servlet.http.HttpSession;
import java.awt.image.BufferedImage;
import java.io.ByteArrayOutputStream;

@Controller
@RequestMapping("/user")
public class UserController {
    
    @Autowired
    private UserService userService;
    
    @Autowired
    private DefaultKaptcha defaultKaptcha;
    
    @Value("${upload.path}")
    private String uploadPath;
    
    @GetMapping("/login")
    public String loginPage() {
        return "user/login";
    }
    
    @GetMapping("/register")
    public String registerPage() {
        return "user/register";
    }
    
    @PostMapping("/login")
    @ResponseBody
    public Result<User> login(@RequestParam String username, 
                              @RequestParam String password,
                              @RequestParam String code,
                              HttpSession session) {
        String sessionCode = (String) session.getAttribute("code");
        if (sessionCode == null || !sessionCode.equalsIgnoreCase(code)) {
            return Result.error("验证码错误");
        }
        
        User user = userService.login(username, password);
        if (user == null) {
            return Result.error("用户名或密码错误");
        }
        
        session.setAttribute("user", user);
        return Result.success(user);
    }
    
    @PostMapping("/register")
    @ResponseBody
    public Result<String> register(User user, @RequestParam String code, HttpSession session) {
        String sessionCode = (String) session.getAttribute("code");
        if (sessionCode == null || !sessionCode.equalsIgnoreCase(code)) {
            return Result.error("验证码错误");
        }
        
        if (userService.register(user)) {
            return Result.success();
        }
        return Result.error("用户名已存在");
    }
    
    @GetMapping("/logout")
    public String logout(HttpSession session) {
        session.removeAttribute("user");
        return "redirect:/";
    }
    
    @GetMapping("/profile")
    public String profile() {
        return "user/profile";
    }
    
    @PostMapping("/update")
    @ResponseBody
    public Result<String> update(User user, HttpSession session) {
        User currentUser = (User) session.getAttribute("user");
        user.setId(currentUser.getId());
        
        if (userService.update(user)) {
            User updated = userService.findById(user.getId());
            session.setAttribute("user", updated);
            return Result.success();
        }
        return Result.error("更新失败");
    }
    
    @PostMapping("/uploadAvatar")
    @ResponseBody
    public Result<String> uploadAvatar(@RequestParam("file") MultipartFile file, HttpSession session) {
        try {
            String filename = FileUtil.upload(file, uploadPath);
            User user = (User) session.getAttribute("user");
            user.setAvatar(filename);
            userService.update(user);
            session.setAttribute("user", user);
            return Result.success("/uploads/" + filename);
        } catch (Exception e) {
            return Result.error("上传失败");
        }
    }
    
    @GetMapping("/captcha")
    public void captcha(HttpServletRequest request, HttpServletResponse response) throws Exception {
        response.setDateHeader("Expires", 0);
        response.setHeader("Cache-Control", "no-store, no-cache, must-revalidate");
        response.addHeader("Cache-Control", "post-check=0, pre-check=0");
        response.setHeader("Pragma", "no-cache");
        response.setContentType("image/jpeg");
        
        String capText = defaultKaptcha.createText();
        request.getSession().setAttribute("code", capText);
        
        BufferedImage bi = defaultKaptcha.createImage(capText);
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        ImageIO.write(bi, "jpg", out);
        byte[] captchaBytes = out.toByteArray();
        response.getOutputStream().write(captchaBytes);
        response.getOutputStream().flush();
    }
}

