package com.system.controller;

import com.system.common.Result;
import com.system.entity.Admin;
import com.system.entity.Tag;
import com.system.service.OperationLogService;
import com.system.service.TagService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.*;

import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpSession;
import java.util.List;
import java.util.Map;

@Controller
@RequestMapping("/admin/tag")
public class AdminTagController {
    
    @Autowired
    private TagService tagService;
    
    @Autowired
    private OperationLogService logService;
    
    @GetMapping("/list")
    public String list(Model model) {
        List<Tag> tags = tagService.findAll();
        Map<Long, Integer> countMap = tagService.countByTag();
        
        model.addAttribute("tags", tags);
        model.addAttribute("countMap", countMap);
        
        return "admin/tag/list";
    }
    
    @GetMapping("/add")
    public String addPage() {
        return "admin/tag/form";
    }
    
    @GetMapping("/edit/{id}")
    public String editPage(@PathVariable Long id, Model model) {
        Tag tag = tagService.findById(id);
        model.addAttribute("tag", tag);
        return "admin/tag/form";
    }
    
    @PostMapping("/save")
    @ResponseBody
    public Result<String> save(Tag tag, HttpSession session, HttpServletRequest request) {
        Admin admin = (Admin) session.getAttribute("admin");
        if (admin == null) {
            return Result.error("请先登录");
        }
        
        String operation = tag.getId() == null ? "新增" : "修改";
        if (tagService.save(tag)) {
            logService.log(admin.getId(), operation, "标签管理", 
                operation + "标签：" + tag.getName(), request.getRemoteAddr());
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
        
        Tag tag = tagService.findById(id);
        if (tagService.delete(id)) {
            logService.log(admin.getId(), "删除", "标签管理", 
                "删除标签：" + tag.getName(), request.getRemoteAddr());
            return Result.success();
        }
        return Result.error("删除失败");
    }
}

