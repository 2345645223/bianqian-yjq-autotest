package com.system.controller;

import com.github.pagehelper.PageInfo;
import com.system.common.Result;
import com.system.entity.Category;
import com.system.entity.Info;
import com.system.entity.Tag;
import com.system.entity.User;
import com.system.service.CategoryService;
import com.system.service.FavoriteService;
import com.system.service.InfoService;
import com.system.service.TagService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.*;

import javax.servlet.http.HttpSession;
import java.util.List;

@Controller
public class IndexController {
    
    @Autowired
    private InfoService infoService;
    
    @Autowired
    private CategoryService categoryService;
    
    @Autowired
    private TagService tagService;
    
    @Autowired
    private FavoriteService favoriteService;
    
    @GetMapping("/")
    public String index(@RequestParam(defaultValue = "1") Integer page,
                       @RequestParam(required = false) Long categoryId,
                       @RequestParam(required = false) Long tagId,
                       @RequestParam(required = false) String keyword,
                       Model model, HttpSession session) {
        User user = (User) session.getAttribute("user");
        Long userId = user != null ? user.getId() : null;
        
        PageInfo<Info> pageInfo = infoService.findAll(page, 10, categoryId, tagId, keyword, userId);
        List<Category> categories = categoryService.findAll();
        List<Tag> tags = tagService.findAll();
        
        model.addAttribute("pageInfo", pageInfo);
        model.addAttribute("categories", categories);
        model.addAttribute("tags", tags);
        model.addAttribute("categoryId", categoryId);
        model.addAttribute("tagId", tagId);
        model.addAttribute("keyword", keyword);
        
        return "index";
    }
    
    @GetMapping("/info/{id}")
    public String detail(@PathVariable Long id, Model model, HttpSession session) {
        User user = (User) session.getAttribute("user");
        Long userId = user != null ? user.getId() : null;
        
        Info info = infoService.findById(id, userId);
        model.addAttribute("info", info);
        
        return "info/detail";
    }
    
    @GetMapping("/favorites")
    public String favorites(@RequestParam(defaultValue = "1") Integer page,
                           Model model, HttpSession session) {
        User user = (User) session.getAttribute("user");
        if (user == null) {
            return "redirect:/user/login";
        }
        
        PageInfo<Info> pageInfo = infoService.findFavorites(page, 10, user.getId());
        model.addAttribute("pageInfo", pageInfo);
        
        return "user/favorites";
    }
    
    @PostMapping("/favorite/add")
    @ResponseBody
    public Result<String> addFavorite(@RequestParam Long infoId, HttpSession session) {
        User user = (User) session.getAttribute("user");
        if (user == null) {
            return Result.error("请先登录");
        }
        
        if (favoriteService.addFavorite(user.getId(), infoId)) {
            return Result.success();
        }
        return Result.error("已收藏过");
    }
    
    @PostMapping("/favorite/remove")
    @ResponseBody
    public Result<String> removeFavorite(@RequestParam Long infoId, HttpSession session) {
        User user = (User) session.getAttribute("user");
        if (user == null) {
            return Result.error("请先登录");
        }
        
        if (favoriteService.removeFavorite(user.getId(), infoId)) {
            return Result.success();
        }
        return Result.error("取消失败");
    }
}

