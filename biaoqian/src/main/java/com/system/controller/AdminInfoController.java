package com.system.controller;

import com.github.pagehelper.PageInfo;
import com.system.common.Result;
import com.system.entity.Admin;
import com.system.entity.Category;
import com.system.entity.Info;
import com.system.entity.Tag;
import com.system.service.CategoryService;
import com.system.service.InfoService;
import com.system.service.OperationLogService;
import com.system.service.TagService;
import com.system.util.FileUtil;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpSession;
import java.util.List;

@Controller
@RequestMapping("/admin/info")
public class AdminInfoController {
    
    @Autowired
    private InfoService infoService;
    
    @Autowired
    private CategoryService categoryService;
    
    @Autowired
    private TagService tagService;
    
    @Autowired
    private OperationLogService logService;
    
    @Value("${upload.path}")
    private String uploadPath;
    
    @GetMapping("/list")
    public String list(@RequestParam(defaultValue = "1") Integer page,
                      @RequestParam(required = false) Long categoryId,
                      @RequestParam(required = false) String keyword,
                      Model model) {
        PageInfo<Info> pageInfo = infoService.findAll(page, 10, categoryId, null, keyword, null);
        List<Category> categories = categoryService.findAll();
        
        model.addAttribute("pageInfo", pageInfo);
        model.addAttribute("categories", categories);
        model.addAttribute("categoryId", categoryId);
        model.addAttribute("keyword", keyword);
        
        return "admin/info/list";
    }
    
    @GetMapping("/add")
    public String addPage(Model model) {
        List<Category> categories = categoryService.findAll();
        List<Tag> tags = tagService.findAll();
        model.addAttribute("categories", categories);
        model.addAttribute("tags", tags);
        return "admin/info/form";
    }
    
    @GetMapping("/edit/{id}")
    public String editPage(@PathVariable Long id, Model model) {
        Info info = infoService.findById(id, null);
        List<Category> categories = categoryService.findAll();
        List<Tag> tags = tagService.findAll();
        
        model.addAttribute("info", info);
        model.addAttribute("categories", categories);
        model.addAttribute("tags", tags);
        
        return "admin/info/form";
    }
    
    @PostMapping("/save")
    @ResponseBody
    public Result<String> save(Info info, Long[] tagIds, HttpSession session, HttpServletRequest request) {
        Admin admin = (Admin) session.getAttribute("admin");
        if (admin == null) {
            return Result.error("请先登录");
        }
        
        String operation = info.getId() == null ? "新增" : "修改";
        if (infoService.save(info, tagIds)) {
            logService.log(admin.getId(), operation, "信息管理", 
                operation + "信息：" + info.getTitle(), request.getRemoteAddr());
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
        
        Info info = infoService.findById(id, null);
        if (infoService.delete(id)) {
            logService.log(admin.getId(), "删除", "信息管理", 
                "删除信息：" + info.getTitle(), request.getRemoteAddr());
            return Result.success();
        }
        return Result.error("删除失败");
    }
    
    @PostMapping("/uploadImage")
    @ResponseBody
    public Result<String> uploadImage(@RequestParam("file") MultipartFile file) {
        try {
            String filename = FileUtil.upload(file, uploadPath);
            return Result.success("/uploads/" + filename);
        } catch (Exception e) {
            return Result.error("上传失败");
        }
    }
}

