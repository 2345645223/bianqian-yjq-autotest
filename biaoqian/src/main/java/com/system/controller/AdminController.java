package com.system.controller;

import com.google.code.kaptcha.impl.DefaultKaptcha;
import com.system.common.Result;
import com.system.entity.Admin;
import com.system.mapper.CategoryMapper;
import com.system.mapper.InfoMapper;
import com.system.mapper.TagMapper;
import com.system.mapper.UserMapper;
import com.system.service.AdminService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.*;

import javax.imageio.ImageIO;
import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpServletResponse;
import javax.servlet.http.HttpSession;
import java.awt.image.BufferedImage;
import java.io.ByteArrayOutputStream;

@Controller
@RequestMapping("/admin")
public class AdminController {
    
    @Autowired
    private AdminService adminService;
    
    @Autowired
    private DefaultKaptcha defaultKaptcha;
    
    @Autowired
    private InfoMapper infoMapper;
    
    @Autowired
    private CategoryMapper categoryMapper;
    
    @Autowired
    private TagMapper tagMapper;
    
    @Autowired
    private UserMapper userMapper;
    
    @GetMapping("/login")
    public String loginPage() {
        return "admin/login";
    }
    
    @PostMapping("/login")
    @ResponseBody
    public Result<Admin> login(@RequestParam String username,
                               @RequestParam String password,
                               @RequestParam String code,
                               HttpSession session) {
        String sessionCode = (String) session.getAttribute("adminCode");
        if (sessionCode == null || !sessionCode.equalsIgnoreCase(code)) {
            return Result.error("验证码错误");
        }
        
        Admin admin = adminService.login(username, password);
        if (admin == null) {
            return Result.error("用户名或密码错误");
        }
        
        session.setAttribute("admin", admin);
        return Result.success(admin);
    }
    
    @GetMapping("/logout")
    public String logout(HttpSession session) {
        session.removeAttribute("admin");
        return "redirect:/admin/login";
    }
    
    @GetMapping("/index")
    public String index(Model model) {
        int infoCount = infoMapper.countAll();
        int categoryCount = categoryMapper.countAll();
        int tagCount = tagMapper.countAll();
        int userCount = userMapper.countAll();
        
        model.addAttribute("infoCount", infoCount);
        model.addAttribute("categoryCount", categoryCount);
        model.addAttribute("tagCount", tagCount);
        model.addAttribute("userCount", userCount);
        
        return "admin/index";
    }
    
    @GetMapping("/captcha")
    public void captcha(HttpServletRequest request, HttpServletResponse response) throws Exception {
        response.setDateHeader("Expires", 0);
        response.setHeader("Cache-Control", "no-store, no-cache, must-revalidate");
        response.addHeader("Cache-Control", "post-check=0, pre-check=0");
        response.setHeader("Pragma", "no-cache");
        response.setContentType("image/jpeg");
        
        String capText = defaultKaptcha.createText();
        request.getSession().setAttribute("adminCode", capText);
        
        BufferedImage bi = defaultKaptcha.createImage(capText);
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        ImageIO.write(bi, "jpg", out);
        byte[] captchaBytes = out.toByteArray();
        response.getOutputStream().write(captchaBytes);
        response.getOutputStream().flush();
    }
}

