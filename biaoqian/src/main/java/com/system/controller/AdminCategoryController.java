package com.system.controller;

import com.system.common.Result;
import com.system.entity.Admin;
import com.system.entity.Category;
import com.system.service.CategoryService;
import com.system.service.OperationLogService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.*;

import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpSession;
import java.util.List;
import java.util.Map;

@Controller
@RequestMapping("/admin/category")
public class AdminCategoryController {
    
    @Autowired
    private CategoryService categoryService;
    
    @Autowired
    private OperationLogService logService;
    
    @GetMapping("/list")
    public String list(Model model) {
        List<Category> categories = categoryService.findAll();
        Map<Long, Integer> countMap = categoryService.countByCategory();
        
        model.addAttribute("categories", categories);
        model.addAttribute("countMap", countMap);
        
        return "admin/category/list";
    }
    
    @GetMapping("/add")
    public String addPage() {
        return "admin/category/form";
    }
    
    @GetMapping("/edit/{id}")
    public String editPage(@PathVariable Long id, Model model) {
        Category category = categoryService.findById(id);
        model.addAttribute("category", category);
        return "admin/category/form";
    }
    
    @PostMapping("/save")
    @ResponseBody
    public Result<String> save(Category category, HttpSession session, HttpServletRequest request) {
        Admin admin = (Admin) session.getAttribute("admin");
        if (admin == null) {
            return Result.error("请先登录");
        }
        
        String operation = category.getId() == null ? "新增" : "修改";
        if (categoryService.save(category)) {
            logService.log(admin.getId(), operation, "分类管理", 
                operation + "分类：" + category.getName(), request.getRemoteAddr());
            return Result.success();
        }
        return Result.error("保存失败");
    }
    
    @PostMapping("/delete/{id}")
    @ResponseBody
    public Result<String> delete(@PathVariable Long id, HttpSession session, HttpServletRequest request) {
        Admin admin = (Admin) session.getAttribute("admin");
        if (admin == null) {
            return Result.error("请先登录");
        }
        
        Category category = categoryService.findById(id);
        if (categoryService.delete(id)) {
            logService.log(admin.getId(), "删除", "分类管理", 
                "删除分类：" + category.getName(), request.getRemoteAddr());
            return Result.success();
        }
        return Result.error("删除失败");
    }
}

